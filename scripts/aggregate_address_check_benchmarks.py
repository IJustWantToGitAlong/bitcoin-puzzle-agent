"""Aggregate fixed-vector secp256k1 + HASH160 benchmarks from independent runners.

Workers repeat public scalar=1. This measures the real address-check pipeline,
not Puzzle #71 candidate enumeration or private-key search.
"""
from __future__ import annotations
import argparse
import json
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

PUZZLE71_CANDIDATES = 1 << 70
EXPECTED_PUBKEY = "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"
EXPECTED_HASH160 = "751e76e8199196d454941c45d1b3a323f1433bd6"
EXPECTED_SCOPE = "fixed scalar=1 known-answer repetition; not a key search"


def aggregate(input_dir: Path, shards: int) -> dict:
    if not isinstance(shards, int) or shards < 1:
        raise ValueError("shards must be a positive integer")
    results, rates = [], []
    for index in range(shards):
        path = input_dir / f"benchmark-shard-{index}.json"
        if not path.is_file():
            raise ValueError(f"missing benchmark shard: {path.name}")
        data = json.loads(path.read_text(encoding="utf-8"))
        known = data.get("known_answer") or {}
        if data.get("benchmark_scope") != EXPECTED_SCOPE:
            raise ValueError(f"unexpected benchmark scope in {path.name}")
        if (known.get("scalar") != "1 (public test vector only)"
                or known.get("compressed_public_key") != EXPECTED_PUBKEY
                or known.get("hash160") != EXPECTED_HASH160
                or known.get("passed") is not True):
            raise ValueError(f"known-answer validation failed in {path.name}")
        measurements = data.get("measurements") or []
        if len(measurements) != 1 or measurements[0].get("workers") != 1:
            raise ValueError(f"expected one single-worker measurement in {path.name}")
        m = measurements[0]
        rate, checks, elapsed = m.get("checks_per_second"), m.get("checks"), m.get("elapsed_seconds")
        if (not isinstance(rate, (int, float)) or rate <= 0
                or not isinstance(checks, int) or checks <= 0
                or not isinstance(elapsed, (int, float)) or elapsed <= 0):
            raise ValueError(f"invalid timing data in {path.name}")
        rates.append(float(rate))
        results.append({"shard": index, "checks": checks, "elapsed_seconds": elapsed,
                        "checks_per_second": rate,
                        "host_cpu_count_reported": data.get("host_cpu_count_reported")})

    combined_rate = sum(rates)
    expected_checks = Fraction(PUZZLE71_CANDIDATES + 1, 2)
    seconds_full = PUZZLE71_CANDIDATES / combined_rate
    seconds_expected = float(expected_checks) / combined_rate
    return {
        "schema": "distributed-secp256k1-hash160-benchmark-v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "benchmark_scope": "parallel fixed scalar=1 known-answer repetitions across independent GitHub-hosted runners; not a key search",
        "verification_passed": True,
        "shards_requested": shards,
        "shards_verified": len(results),
        "known_answer": {"scalar": "1 (public test vector only)",
                         "compressed_public_key": EXPECTED_PUBKEY,
                         "hash160": EXPECTED_HASH160,
                         "passed_on_every_shard": True},
        "total_fixed_vector_checks": sum(r["checks"] for r in results),
        "sum_of_independent_runner_rates_checks_per_second": combined_rate,
        "candidate_count_for_puzzle71": str(PUZZLE71_CANDIDATES),
        "expected_checks_uniform_target_assumption": f"{PUZZLE71_CANDIDATES // 2}.5",
        "illustrative_full_interval_years_365d": seconds_full / (365 * 86400),
        "illustrative_expected_hit_years_365d": seconds_expected / (365 * 86400),
        "shard_results": results,
        "limitations": [
            "Every worker repeats scalar=1; no Puzzle #71 candidate scalar is tested.",
            "Summed rates estimate concurrent CPU capacity only; they do not prove long-run linear scaling.",
            "GitHub runner allocation, virtualization, and shared-host contention affect results.",
            "This is not a GPU benchmark and does not measure RTX 5080 hardware.",
            "No private-key candidate list, wallet, secret, or transaction is accessed."
        ]
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--shards", type=int, default=8)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = aggregate(args.input_dir, args.shards)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
