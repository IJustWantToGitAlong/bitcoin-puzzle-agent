"""Distributed deterministic SHA-256 shard benchmark.

This is a synthetic workload only. It does not derive/search Bitcoin private
keys, inspect wallets, or attempt Puzzle #71. Each shard scans a disjoint
integer interval for a known synthetic SHA-256 target. The aggregator checks
complete, non-overlapping coverage and independently verifies the hit.
"""
import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

DOMAIN = b"bitcoin-puzzle-agent/distributed-benchmark/v1:"
DEFAULT_SHARDS = 8
DEFAULT_CANDIDATES_PER_SHARD = 100_000


def digest_nonce(nonce: int) -> str:
    if nonce < 0:
        raise ValueError("nonce must be non-negative")
    return hashlib.sha256(DOMAIN + nonce.to_bytes(16, "big")).hexdigest()


def shard_bounds(shard_index: int, shards: int, candidates_per_shard: int):
    if shards < 1 or candidates_per_shard < 1:
        raise ValueError("shards and candidates_per_shard must be positive")
    if not 0 <= shard_index < shards:
        raise ValueError("shard_index must be in [0, shards)")
    start = shard_index * candidates_per_shard
    return start, start + candidates_per_shard


def run_shard(shard_index: int, shards: int, candidates_per_shard: int):
    start_nonce, stop_nonce = shard_bounds(shard_index, shards, candidates_per_shard)
    target_nonce = shards * candidates_per_shard - 1
    target_digest = digest_nonce(target_nonce)
    started_at = datetime.now(timezone.utc)
    start = time.perf_counter()
    checked = 0
    found = None

    for nonce in range(start_nonce, stop_nonce):
        candidate_digest = digest_nonce(nonce)
        checked += 1
        if candidate_digest == target_digest:
            found = {"nonce": nonce, "digest": candidate_digest}
            break

    elapsed = time.perf_counter() - start
    finished_at = datetime.now(timezone.utc)
    return {
        "schema": "distributed-sha256-shard-v1",
        "synthetic_workload_only": True,
        "shard_index": shard_index,
        "shards": shards,
        "start_nonce": start_nonce,
        "stop_nonce_exclusive": stop_nonce,
        "checked": checked,
        "target_digest": target_digest,
        "found": found,
        "started_utc": started_at.isoformat(),
        "finished_utc": finished_at.isoformat(),
        "elapsed_seconds": round(elapsed, 6),
        "hashes_per_second": round(checked / elapsed, 3) if elapsed else None,
    }


def verify_results(input_dir: Path, shards: int, candidates_per_shard: int):
    results = []
    for index in range(shards):
        path = input_dir / f"shard-{index}.json"
        if not path.is_file():
            raise ValueError(f"missing shard result: {path.name}")
        data = json.loads(path.read_text(encoding="utf-8"))
        expected_start, expected_stop = shard_bounds(index, shards, candidates_per_shard)
        if data.get("schema") != "distributed-sha256-shard-v1":
            raise ValueError(f"invalid schema in {path.name}")
        if data.get("synthetic_workload_only") is not True:
            raise ValueError(f"scope marker missing in {path.name}")
        if data.get("shard_index") != index or data.get("shards") != shards:
            raise ValueError(f"shard identity mismatch in {path.name}")
        if data.get("start_nonce") != expected_start or data.get("stop_nonce_exclusive") != expected_stop:
            raise ValueError(f"range mismatch in {path.name}")
        if data.get("checked") != candidates_per_shard:
            raise ValueError(f"incomplete shard {index}: checked {data.get('checked')}")
        results.append(data)

    hits = [r["found"] for r in results if r.get("found") is not None]
    target_nonce = shards * candidates_per_shard - 1
    target_digest = digest_nonce(target_nonce)
    if len(hits) != 1 or hits[0] != {"nonce": target_nonce, "digest": target_digest}:
        raise ValueError("expected exactly one independently verifiable synthetic target hit")

    total_checked = sum(r["checked"] for r in results)
    elapsed_values = [r["elapsed_seconds"] for r in results]
    aggregate_parallel_rate = round(total_checked / max(elapsed_values), 3) if max(elapsed_values) else None
    return {
        "schema": "distributed-sha256-aggregate-v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "benchmark_scope": "synthetic SHA-256 target search across disjoint shards; not Bitcoin key search",
        "synthetic_workload_only": True,
        "verification_passed": True,
        "shards_requested": shards,
        "shards_verified": len(results),
        "candidates_per_shard": candidates_per_shard,
        "total_candidates_checked": total_checked,
        "unique_verified_hits": len(hits),
        "verified_hit_nonce": target_nonce,
        "verified_hit_digest": target_digest,
        "slowest_shard_seconds": max(elapsed_values),
        "aggregate_rate_using_slowest_shard_seconds": aggregate_parallel_rate,
        "shard_results": results,
        "limitations": [
            "This is a synthetic SHA-256 workload and is not secp256k1 or HASH160.",
            "It does not search, derive, or store Bitcoin private keys and does not search Puzzle #71.",
            "GitHub runner scheduling, CPU allocation, and virtualization affect throughput.",
            "The aggregate rate uses the slowest shard's measured compute time and excludes queue/checkout overhead."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    shard_parser = sub.add_parser("shard")
    shard_parser.add_argument("--shard-index", type=int, required=True)
    shard_parser.add_argument("--shards", type=int, default=DEFAULT_SHARDS)
    shard_parser.add_argument("--candidates-per-shard", type=int, default=DEFAULT_CANDIDATES_PER_SHARD)
    shard_parser.add_argument("--output", required=True)
    verify_parser = sub.add_parser("verify")
    verify_parser.add_argument("--shards", type=int, default=DEFAULT_SHARDS)
    verify_parser.add_argument("--candidates-per-shard", type=int, default=DEFAULT_CANDIDATES_PER_SHARD)
    verify_parser.add_argument("--input-dir", required=True)
    verify_parser.add_argument("--output", required=True)
    args = parser.parse_args()

    if args.command == "shard":
        result = run_shard(args.shard_index, args.shards, args.candidates_per_shard)
        output = Path(args.output)
    else:
        result = verify_results(Path(args.input_dir), args.shards, args.candidates_per_shard)
        output = Path(args.output)

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
