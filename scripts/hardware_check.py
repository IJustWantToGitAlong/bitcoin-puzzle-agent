#!/usr/bin/env python3
"""Read-only hardware inventory and conservative workload recommendations.

This module does not start a miner, allocate GPU memory, or search private keys.
NVIDIA telemetry is read through nvidia-smi when available.
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
from typing import Any


def _memory_bytes() -> tuple[int | None, int | None]:
    if os.name == "nt":
        try:
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            status = MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(status)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return int(status.ullTotalPhys), int(status.ullAvailPhys)
        except (AttributeError, OSError, TypeError):
            pass
    try:
        pages = os.sysconf("SC_PHYS_PAGES")
        page_size = os.sysconf("SC_PAGE_SIZE")
        available = os.sysconf("SC_AVPHYS_PAGES")
        return int(pages * page_size), int(available * page_size)
    except (AttributeError, OSError, ValueError):
        return None, None


def _nvidia_gpus() -> list[dict[str, Any]]:
    executable = shutil.which("nvidia-smi")
    if not executable:
        return []
    query = [
        executable,
        "--query-gpu=name,memory.total,memory.free,temperature.gpu,utilization.gpu,power.draw,power.limit",
        "--format=csv,noheader,nounits",
    ]
    try:
        result = subprocess.run(query, capture_output=True, text=True, timeout=8, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return []
    if result.returncode != 0:
        return []
    devices = []
    for index, line in enumerate(result.stdout.splitlines()):
        fields = [part.strip() for part in line.split(",")]
        if len(fields) != 7:
            continue
        name, total, free, temp, util, power, limit = fields
        def number(value: str) -> float | None:
            try:
                return float(value)
            except ValueError:
                return None
        devices.append({
            "index": index,
            "name": name,
            "memory_total_mib": number(total),
            "memory_free_mib": number(free),
            "temperature_c": number(temp),
            "utilization_percent": number(util),
            "power_draw_w": number(power),
            "power_limit_w": number(limit),
            "telemetry_source": "nvidia-smi",
        })
    return devices


def inspect_hardware() -> dict[str, Any]:
    logical = os.cpu_count() or 1
    physical_estimate = max(1, logical // 2)
    total_memory, available_memory = _memory_bytes()
    gpus = _nvidia_gpus()

    # Conservative defaults: leave capacity for the desktop and other apps.
    cpu_workers = max(1, physical_estimate // 2)
    if available_memory is not None and total_memory:
        # Keep at least 2 GiB or 35% of RAM free, whichever is larger.
        reserve = max(2 * 1024**3, int(total_memory * 0.35))
        memory_headroom = max(0, available_memory - reserve)
    else:
        memory_headroom = None

    gpu_advice = []
    for gpu in gpus:
        temp = gpu["temperature_c"]
        free = gpu["memory_free_mib"]
        if temp is not None and temp >= 80:
            state = "cool_down"
        elif free is not None and gpu["memory_total_mib"] and free < gpu["memory_total_mib"] * 0.10:
            state = "memory_pressure"
        else:
            state = "eligible_for_benchmark_only"
        gpu_advice.append({"index": gpu["index"], "state": state})

    return {
        "schema_version": 1,
        "mode": "read_only_hardware_check",
        "host": {
            "platform": platform.platform(),
            "processor": platform.processor() or "unknown",
            "logical_cpu_count": logical,
            "physical_cpu_count_estimate": physical_estimate,
            "ram_total_bytes": total_memory,
            "ram_available_bytes": available_memory,
            "ram_workload_headroom_bytes": memory_headroom,
        },
        "gpus": gpus,
        "recommendation": {
            "initial_cpu_worker_limit": cpu_workers,
            "gpu_advice": gpu_advice,
            "policy": "conservative_idle-friendly",
            "notes": [
                "Inventory only: no workload was started.",
                "Physical core count is estimated as half the logical count.",
                "A real worker must implement pause/resume and enforce thermal, memory, and user-activity limits.",
                "Do not infer CUDA support from an NVIDIA name alone; verify driver and CUDA runtime compatibility.",
            ],
        },
    }


def main() -> int:
    report = inspect_hardware()
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
