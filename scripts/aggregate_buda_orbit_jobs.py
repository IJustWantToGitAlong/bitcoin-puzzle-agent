"""Validate and aggregate completed BUDA finite-ring orbit jobs."""
from __future__ import annotations
import argparse, json, re
from collections import Counter
from pathlib import Path

CLASSIFICATION = "exact finite-ring orbit verification; no key search"

def expected_histogram(width):
    return {1: 1, 3: 1, 6: (4**width - 4)//6}

def aggregate(paths):
    if not paths:
        raise ValueError("no result files supplied")
    results = [json.loads(p.read_text(encoding="utf-8")) for p in paths]
    widths = {r.get("width") for r in results}
    if len(widths) != 1:
        raise ValueError("all results must have the same width")
    width = widths.pop()
    if isinstance(width, bool) or not isinstance(width, int) or not 1 <= width <= 15:
        raise ValueError("invalid width")

    intervals, histogram = [], Counter()
    for r in results:
        if r.get("schema_version") != 1 or r.get("classification") != CLASSIFICATION:
            raise ValueError("unrecognized result schema or classification")
        if r.get("modulus") != 1 << width:
            raise ValueError("result modulus does not match width")
        start, stop = r.get("start_index"), r.get("stop_index")
        if (isinstance(start, bool) or not isinstance(start, int) or
            isinstance(stop, bool) or not isinstance(stop, int) or
            not 0 <= start < stop <= 4**width):
            raise ValueError("invalid result interval")
        if r.get("residue_indices_processed") != stop - start:
            raise ValueError("processed-residue count does not match interval")
        if not re.fullmatch(r"[0-9a-f]{64}", str(r.get("input_sha256", ""))):
            raise ValueError("missing or invalid task input SHA-256")
        safety = r.get("safety", {})
        if any(safety.get(k) is not False for k in
               ("private_key_search", "secret_material", "transaction_signing")):
            raise ValueError("unexpected safety metadata")

        partial = Counter()
        for size_text, count in r.get("orbit_size_histogram", {}).items():
            size = int(size_text)
            if size not in (1, 3, 6) or isinstance(count, bool) or not isinstance(count, int) or count < 0:
                raise ValueError("invalid partial histogram")
            partial[size] += count
        if r.get("canonical_representatives") != sum(partial.values()):
            raise ValueError("canonical representative count mismatch")
        if r.get("represented_residues") != sum(k*v for k,v in partial.items()):
            raise ValueError("represented-residue count mismatch")
        intervals.append((start, stop))
        histogram.update(partial)

    cursor = 0
    for start, stop in sorted(intervals):
        if start != cursor:
            raise ValueError("result intervals overlap or leave a gap")
        cursor = stop
    if cursor != 4**width:
        raise ValueError(f"coverage incomplete: {cursor} of {4**width} residues")
    expected = expected_histogram(width)
    actual = {k: histogram[k] for k in (1,3,6) if histogram[k]}
    if actual != {k:v for k,v in expected.items() if v}:
        raise ValueError(f"orbit histogram mismatch: expected {expected}, got {actual}")
    return {
        "schema_version": 1,
        "classification": "aggregated exact finite-ring orbit verification; no key search",
        "width": width, "modulus": 1 << width, "residue_space_size": 4**width,
        "jobs_aggregated": len(results), "intervals_cover_exactly_once": True,
        "orbit_size_histogram": {str(k): histogram[k] for k in (1,3,6) if histogram[k]},
        "expected_orbit_size_histogram": {str(k): v for k,v in expected.items() if v},
        "all_checks_passed": True,
        "safety": {"private_key_search": False, "secret_material": False, "transaction_signing": False}
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("aggregate.json"))
    args = parser.parse_args()
    result = aggregate(sorted(args.input_dir.glob("*.json")))
    args.output.write_text(json.dumps(result, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
