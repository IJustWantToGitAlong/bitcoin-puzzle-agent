"""Conservative, side-effect-free workload safety policy.

This module only decides whether a worker may run. It does not start, stop,
or control processes and deliberately fails closed on missing host telemetry.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


@dataclass(frozen=True)
class GovernorConfig:
    max_cpu_percent: float = 80.0
    max_gpu_temperature_c: float = 80.0
    gpu_resume_temperature_c: float = 72.0
    min_free_vram_fraction: float = 0.10
    reserve_memory_bytes: int = 2 * 1024**3
    reserve_memory_fraction: float = 0.35
    max_telemetry_age_seconds: float = 15.0
    pause_on_battery: bool = True


def evaluate(snapshot: dict[str, Any], config: GovernorConfig = GovernorConfig()) -> dict[str, Any]:
    """Return a conservative CPU/GPU run decision from one telemetry snapshot.

    Required host fields: cpu_percent, available_memory_bytes,
    total_memory_bytes, on_battery, telemetry_age_seconds.
    A missing/invalid required field pauses all work.
    """
    reasons: list[str] = []
    required = ("cpu_percent", "available_memory_bytes", "total_memory_bytes",
                "on_battery", "telemetry_age_seconds")
    missing = [key for key in required if key not in snapshot or snapshot[key] is None]
    if missing:
        reasons.append("missing telemetry: " + ", ".join(missing))
        return {"state": "paused", "cpu_allowed": False, "gpu_allowed": {},
                "reasons": reasons}

    try:
        age = float(snapshot["telemetry_age_seconds"])
        cpu = float(snapshot["cpu_percent"])
        available = int(snapshot["available_memory_bytes"])
        total = int(snapshot["total_memory_bytes"])
    except (TypeError, ValueError):
        return {"state": "paused", "cpu_allowed": False, "gpu_allowed": {},
                "reasons": ["invalid host telemetry"]}

    if age < 0 or age > config.max_telemetry_age_seconds:
        reasons.append("telemetry is stale")
    if not 0 <= cpu <= 100 or total <= 0 or available < 0:
        reasons.append("host telemetry is outside valid bounds")
    if bool(snapshot["on_battery"]) and config.pause_on_battery:
        reasons.append("on battery power")
    reserve = max(config.reserve_memory_bytes, int(total * config.reserve_memory_fraction))
    if available < reserve:
        reasons.append("available RAM is below the safety reserve")
    if cpu >= config.max_cpu_percent:
        reasons.append("CPU utilization is at or above the configured ceiling")

    host_ok = not reasons
    gpu_decisions: dict[str, dict[str, Any]] = {}
    for gpu in snapshot.get("gpus", []):
        ident = str(gpu.get("index", len(gpu_decisions)))
        gpu_reasons: list[str] = []
        temp = gpu.get("temperature_c")
        free = gpu.get("memory_free_mib")
        total_vram = gpu.get("memory_total_mib")
        if temp is None:
            gpu_reasons.append("GPU temperature unavailable")
        else:
            try:
                if float(temp) >= config.max_gpu_temperature_c:
                    gpu_reasons.append("GPU temperature at or above safety ceiling")
            except (TypeError, ValueError):
                gpu_reasons.append("invalid GPU temperature telemetry")
        try:
            free_mib, total_mib = int(free), int(total_vram)
            if total_mib <= 0 or free_mib < 0 or free_mib > total_mib:
                raise ValueError
            if free_mib / total_mib < config.min_free_vram_fraction:
                gpu_reasons.append("free VRAM below safety reserve")
        except (TypeError, ValueError):
            gpu_reasons.append("GPU memory telemetry unavailable or invalid")
        gpu_decisions[ident] = {
            "allowed": host_ok and not gpu_reasons,
            "reasons": gpu_reasons if host_ok else list(reasons) + gpu_reasons,
        }

    return {
        "state": "ready" if host_ok else "paused",
        "cpu_allowed": host_ok,
        "gpu_allowed": gpu_decisions,
        "reserve_memory_bytes": reserve,
        "reasons": reasons,
    }


def policy_dict(config: GovernorConfig = GovernorConfig()) -> dict[str, Any]:
    """JSON-friendly policy values for status screens and diagnostics."""
    return asdict(config)
