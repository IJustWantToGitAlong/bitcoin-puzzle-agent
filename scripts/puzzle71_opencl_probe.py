"""Discover local OpenCL devices for planning a future GPU benchmark.

This is a hardware capability probe only. It does not launch a kernel, measure
secp256k1/HASH160 throughput, generate candidate keys, or search Puzzle #71.
Install PyOpenCL separately (for example: python -m pip install pyopencl).
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def _read(device, name, default=None):
    try:
        return getattr(device, name)
    except Exception:
        return default


def probe_opencl(cl_module=None):
    if cl_module is None:
        try:
            import pyopencl as cl_module
        except ImportError:
            return {
                "status": "pyopencl_not_installed",
                "platforms": [],
                "devices": [],
                "kernel_benchmark": "not_implemented",
            }

    platforms_out = []
    devices_out = []
    try:
        platforms = cl_module.get_platforms()
    except Exception as exc:
        return {
            "status": "no_usable_opencl_platform",
            "error": f"{type(exc).__name__}: {exc}",
            "platforms": [],
            "devices": [],
            "kernel_benchmark": "not_implemented",
        }

    for platform in platforms:
        platform_info = {
            "name": str(_read(platform, "name", "unknown")).strip(),
            "vendor": str(_read(platform, "vendor", "unknown")).strip(),
            "version": str(_read(platform, "version", "unknown")).strip(),
        }
        platforms_out.append(platform_info)
        try:
            devices = platform.get_devices()
        except Exception:
            devices = []
        for device in devices:
            device_type = _read(device, "type")
            try:
                device_type = cl_module.device_type.to_string(device_type)
            except Exception:
                device_type = str(device_type or "unknown")
            devices_out.append({
                "platform": platform_info["name"],
                "name": str(_read(device, "name", "unknown")).strip(),
                "vendor": str(_read(device, "vendor", "unknown")).strip(),
                "type": device_type,
                "version": str(_read(device, "version", "unknown")).strip(),
                "driver_version": str(_read(device, "driver_version", "unknown")).strip(),
                "compute_units": _read(device, "max_compute_units"),
                "global_memory_bytes": _read(device, "global_mem_size"),
                "max_clock_frequency_mhz": _read(device, "max_clock_frequency"),
                "max_work_group_size": _read(device, "max_work_group_size"),
            })

    return {
        "status": "devices_found" if devices_out else "no_opencl_devices",
        "platforms": platforms_out,
        "devices": devices_out,
        "kernel_benchmark": "not_implemented",
        "next_requirement": (
            "A separately validated secp256k1 plus SHA-256/RIPEMD-160 OpenCL "
            "kernel and known-answer tests are required before reporting "
            "Puzzle #71 candidate throughput."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="reports/puzzle71_opencl_probe.json")
    args = parser.parse_args()
    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "OpenCL hardware discovery only; not a GPU throughput benchmark",
        **probe_opencl(),
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
