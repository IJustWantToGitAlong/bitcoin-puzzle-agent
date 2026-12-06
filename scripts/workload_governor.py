#!/usr/bin/env python3
"""Read-only live telemetry monitor with conservative pause/resume hysteresis.

This command does not launch or control a compute worker. It reports whether
future bounded benchmark batches would be permitted by the current policy.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from typing import Any

from scripts.hardware_check import _memory_bytes, _nvidia_gpus
from scripts.workload_policy import GovernorConfig, evaluate


class CpuSampler:
    def __init__(self) -> None:
        self.previous: tuple[int, int] | None = None

    def sample(self) -> float | None:
        try:
            if os.name == "nt":
                import ctypes
                from ctypes import wintypes

                idle, kernel, user = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
                if not ctypes.windll.kernel32.GetSystemTimes(
                    ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)
                ):
                    return None
                def ticks(ft: Any) -> int:
                    return (ft.dwHighDateTime << 32) | ft.dwLowDateTime
                idle_now = ticks(idle)
                total_now = ticks(kernel) + ticks(user)
            else:
                with open("/proc/stat", "r", encoding="ascii") as stream:
                    fields = stream.readline().split()[1:]
                values = [int(value) for value in fields]
                idle_now = values[3] + (values[4] if len(values) > 4 else 0)
                total_now = sum(values)
            previous = self.previous
            self.previous = (idle_now, total_now)
            if previous is None:
                return None
            idle_delta = idle_now - previous[0]
            total_delta = total_now - previous[1]
            if total_delta <= 0 or idle_delta < 0:
                return None
            return max(0.0, min(100.0, 100.0 * (1.0 - idle_delta / total_delta)))
        except (OSError, ValueError, IndexError, AttributeError):
            return None


def on_battery() -> bool | None:
    if os.name == "nt":
        try:
            import ctypes
            class SYSTEM_POWER_STATUS(ctypes.Structure):
                _fields_ = [
                    ("ACLineStatus", ctypes.c_ubyte),
                    ("BatteryFlag", ctypes.c_ubyte),
                    ("BatteryLifePercent", ctypes.c_ubyte),
                    ("SystemStatusFlag", ctypes.c_ubyte),
                    ("BatteryLifeTime", ctypes.c_ulong),
                    ("BatteryFullLifeTime", ctypes.c_ulong),
                ]
            status = SYSTEM_POWER_STATUS()
            if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)):
                return status.ACLineStatus == 0
        except (AttributeError, OSError):
            return None
        return None
    if sys.platform.startswith("linux"):
        base = "/sys/class/power_supply"
        try:
            for name in os.listdir(base):
                path = os.path.join(base, name)
                try:
                    with open(os.path.join(path, "type"), encoding="ascii") as f:
                        kind = f.read().strip()
                    if kind == "Battery":
                        with open(os.path.join(path, "status"), encoding="ascii") as f:
                            return f.read().strip().lower() != "charging" and _linux_ac_online()
                except OSError:
                    continue
            return False if _linux_ac_online() else None
        except OSError:
            return None
    return None


def _linux_ac_online() -> bool:
    base = "/sys/class/power_supply"
    try:
        for name in os.listdir(base):
            path = os.path.join(base, name)
            try:
                with open(os.path.join(path, "type"), encoding="ascii") as f:
                    if f.read().strip() == "Mains":
                        with open(os.path.join(path, "online"), encoding="ascii") as f:
                            return f.read().strip() == "1"
            except OSError:
                continue
    except OSError:
        pass
    return False


class HysteresisGovernor:
    """Requires sustained cool readings before reopening a throttled device."""
    def __init__(self, config: GovernorConfig = GovernorConfig(),
                 resume_seconds: float = 60.0) -> None:
        self.config = config
        self.resume_seconds = resume_seconds
        self.gpu_latched: set[str] = set()
        self.gpu_cool_since: dict[str, float] = {}
        self.cpu_latched = False
        self.cpu_cool_since: float | None = None

    def decide(self, snapshot: dict[str, Any], now: float | None = None) -> dict[str, Any]:
        now = time.monotonic() if now is None else now
        result = evaluate(snapshot, self.config)
        cpu = snapshot.get("cpu_percent")
        if cpu is None:
            self.cpu_latched = True
            self.cpu_cool_since = None
        elif cpu >= self.config.max_cpu_percent:
            self.cpu_latched = True
            self.cpu_cool_since = None
        elif self.cpu_latched:
            if cpu <= 65:
                if self.cpu_cool_since is None:
                    self.cpu_cool_since = now
                if now - self.cpu_cool_since >= self.resume_seconds:
                    self.cpu_latched = False
                    self.cpu_cool_since = None
            else:
                self.cpu_cool_since = None

        gpu_map = {str(g.get("index", i)): g for i, g in enumerate(snapshot.get("gpus", []))}
        for ident, gpu in gpu_map.items():
            temp = gpu.get("temperature_c")
            free, total = gpu.get("memory_free_mib"), gpu.get("memory_total_mib")
            memory_ok = False
            try:
                memory_ok = int(total) > 0 and int(free) / int(total) >= self.config.min_free_vram_fraction
            except (TypeError, ValueError, ZeroDivisionError):
                pass
            if temp is None or not memory_ok:
                self.gpu_latched.add(ident)
                self.gpu_cool_since.pop(ident, None)
            elif float(temp) >= self.config.max_gpu_temperature_c:
                self.gpu_latched.add(ident)
                self.gpu_cool_since.pop(ident, None)
            elif ident in self.gpu_latched:
                if float(temp) <= self.config.gpu_resume_temperature_c:
                    started = self.gpu_cool_since.setdefault(ident, now)
                    if now - started >= self.resume_seconds:
                        self.gpu_latched.discard(ident)
                        self.gpu_cool_since.pop(ident, None)
                else:
                    self.gpu_cool_since.pop(ident, None)

        host_ok = result["cpu_allowed"] and not self.cpu_latched
        result["cpu_allowed"] = host_ok
        result["state"] = "ready" if host_ok else "paused"
        for ident, decision in result["gpu_allowed"].items():
            decision["allowed"] = host_ok and decision["allowed"] and ident not in self.gpu_latched
            if ident in self.gpu_latched:
                decision["reasons"].append("GPU latched in cooldown; requires sustained temperature at or below resume threshold")
        return result


def collect_snapshot(sampler: CpuSampler, previous_time: float | None) -> tuple[dict[str, Any], float]:
    cpu = sampler.sample()
    total, available = _memory_bytes()
    battery = on_battery()
    snapshot = {
        "cpu_percent": cpu,
        "available_memory_bytes": available,
        "total_memory_bytes": total,
        "on_battery": battery,
        "telemetry_age_seconds": 0,
        "gpus": _nvidia_gpus(),
    }
    # A first CPU sample is intentionally unknown; take a second sample next cycle.
    if cpu is None or total is None or available is None or battery is None:
        for key in ("cpu_percent", "available_memory_bytes", "total_memory_bytes", "on_battery"):
            if snapshot[key] is None:
                snapshot[key] = None
    return snapshot, time.monotonic()


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only workload safety monitor")
    parser.add_argument("--interval", type=float, default=5.0, help="sampling interval in seconds (minimum 2)")
    parser.add_argument("--resume-seconds", type=float, default=60.0, help="cool time required before automatic resume")
    parser.add_argument("--once", action="store_true", help="print one telemetry snapshot and exit")
    args = parser.parse_args()
    if args.interval < 2 or args.resume_seconds < 0:
        parser.error("--interval must be at least 2 and --resume-seconds cannot be negative")

    sampler = CpuSampler()
    governor = HysteresisGovernor(resume_seconds=args.resume_seconds)
    print("READ-ONLY MONITOR: no worker is started or controlled. Ctrl+C exits.", flush=True)
    try:
        while True:
            snapshot, _ = collect_snapshot(sampler, None)
            decision = governor.decide(snapshot)
            print(json.dumps({
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                "cpu_percent": snapshot["cpu_percent"],
                "ram_available_gib": round(snapshot["available_memory_bytes"] / 1024**3, 2)
                    if snapshot["available_memory_bytes"] is not None else None,
                "on_battery": snapshot["on_battery"],
                "gpu_count": len(snapshot["gpus"]),
                "decision": decision,
            }, indent=2), flush=True)
            if args.once:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nMonitor stopped. No compute process was running.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
