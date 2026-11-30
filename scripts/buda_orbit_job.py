"""BUDA worker for exact finite-ring Eisenstein-unit orbit verification.

This is a mathematical verification workload over (Z/2^W Z)^2.
It does not perform elliptic-curve key search or process secret material.
"""
from __future__ import annotations
import argparse, hashlib, json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

def unit_orbit(z: tuple[int, int], modulus: int) -> frozenset[tuple[int, int]]:
    a, b = z
    orbit = set()
    current = (a, b)
    for _ in range(3):
        x, y = current
        orbit.add(current)
        orbit.add((-x % modulus, -y % modulus))
        current = (-y % modulus, (x - y) % modulus)
    return frozenset(orbit)

def run_job(task: dict) -> dict:
    if not isinstance(task, dict) or task.get("schema_version") != 1:
        raise ValueError("task must be a schema_version=1 JSON object")
    width, start, stop = (task.get(k) for k in ("width", "start_index", "stop_index"))
    for name, value in (("width", width), ("start_index", start), ("stop_index", stop)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{name} must be an integer")
    if not 1 <= width <= 15:
        raise ValueError("width must be between 1 and 15")
    modulus, total = 1 << width, 4**width
    if not 0 <= start < stop <= total:
        raise ValueError("require 0 <= start_index < stop_index <= 4^width")
    histogram = Counter()
    for index in range(start, stop):
        z = divmod(index, modulus)
        orbit = unit_orbit(z, modulus)
        if z == min(orbit):
            histogram[len(orbit)] += 1
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "exact finite-ring orbit verification; no key search",
        "width": width, "modulus": modulus,
        "start_index": start, "stop_index": stop,
        "residue_indices_processed": stop - start,
        "canonical_representatives": sum(histogram.values()),
        "orbit_size_histogram": {str(k): histogram[k] for k in sorted(histogram)},
        "represented_residues": sum(k*v for k,v in histogram.items()),
        "input_sha256": hashlib.sha256(json.dumps(task, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "safety": {"private_key_search": False, "secret_material": False, "transaction_signing": False}
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("task.json"))
    parser.add_argument("--output", type=Path, default=Path("result.json"))
    args = parser.parse_args()
    result = run_job(json.loads(args.input.read_text(encoding="utf-8")))
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
