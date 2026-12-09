"""Fixed-vector secp256k1 arithmetic benchmark; not a key search.

Each worker evaluates a disjoint set of small, public scalar-multiplication
test inputs against the standard generator. It never reads puzzle ranges,
wallet data, or candidate private keys.
"""
import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)
IDENTITY = None
SCHEMA = "secp256k1-fixed-vector-shard-v1"


def point_add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    x1, y1 = a
    x2, y2 = b
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if a == b:
        slope = (3 * x1 * x1) * pow(2 * y1, -1, P) % P
    else:
        slope = (y2 - y1) * pow((x2 - x1) % P, -1, P) % P
    x3 = (slope * slope - x1 - x2) % P
    y3 = (slope * (x1 - x3) - y1) % P
    return x3, y3


def scalar_mult(k, point=G):
    if not 0 <= k < N:
        raise ValueError("scalar must be in [0, curve_order)")
    result = None
    addend = point
    while k:
        if k & 1:
            result = point_add(result, addend)
        addend = point_add(addend, addend)
        k >>= 1
    return result


def on_curve(point):
    if point is None:
        return True
    x, y = point
    return 0 <= x < P and 0 <= y < P and (y * y - (x * x * x + 7)) % P == 0


def vector_digest(k, point):
    if point is None:
        raw = b"INFINITY"
    else:
        raw = point[0].to_bytes(32, "big") + point[1].to_bytes(32, "big")
    return hashlib.sha256(k.to_bytes(32, "big") + raw).hexdigest()


def bounds(index, shards, per_shard):
    if shards < 1 or per_shard < 1 or not 0 <= index < shards:
        raise ValueError("invalid shard configuration")
    start = 1 + index * per_shard
    return start, start + per_shard


def run_shard(index, shards, per_shard):
    start_k, stop_k = bounds(index, shards, per_shard)
    started = time.perf_counter()
    checked = 0
    digest = hashlib.sha256()
    for k in range(start_k, stop_k):
        point = scalar_mult(k)
        if not on_curve(point):
            raise ValueError(f"curve validation failed for fixed vector {k}")
        digest.update(bytes.fromhex(vector_digest(k, point)))
        checked += 1
    elapsed = time.perf_counter() - started
    return {
        "schema": SCHEMA,
        "fixed_public_test_vectors_only": True,
        "shard_index": index,
        "shards": shards,
        "start_scalar_inclusive": start_k,
        "stop_scalar_exclusive": stop_k,
        "vectors_checked": checked,
        "result_digest": digest.hexdigest(),
        "elapsed_seconds": round(elapsed, 6),
        "vectors_per_second": round(checked / elapsed, 3) if elapsed else None,
    }


def verify(input_dir, shards, per_shard):
    results = []
    for i in range(shards):
        path = input_dir / f"secp-shard-{i}.json"
        if not path.is_file():
            raise ValueError(f"missing result {path.name}")
        d = json.loads(path.read_text(encoding="utf-8"))
        start, stop = bounds(i, shards, per_shard)
        if d.get("schema") != SCHEMA or d.get("fixed_public_test_vectors_only") is not True:
            raise ValueError(f"invalid scope/schema in {path.name}")
        if (d.get("shard_index"), d.get("shards")) != (i, shards):
            raise ValueError(f"shard identity mismatch in {path.name}")
        if (d.get("start_scalar_inclusive"), d.get("stop_scalar_exclusive")) != (start, stop):
            raise ValueError(f"range mismatch in {path.name}")
        if d.get("vectors_checked") != per_shard or len(d.get("result_digest", "")) != 64:
            raise ValueError(f"incomplete or malformed result in {path.name}")
        results.append(d)
    total = sum(x["vectors_checked"] for x in results)
    slowest = max(x["elapsed_seconds"] for x in results)
    return {
        "schema": "secp256k1-fixed-vector-aggregate-v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "fixed small public scalar-multiplication vectors only; not private-key search",
        "verification_passed": True,
        "shards_verified": len(results),
        "vectors_checked": total,
        "aggregate_vectors_per_second": round(total / slowest, 3) if slowest else None,
        "shard_results": results,
        "limitations": [
            "Pure-Python affine arithmetic is a reference benchmark, not an optimized Bitcoin implementation.",
            "Small fixed public test vectors do not represent searching Puzzle #71's keyspace.",
            "GitHub runner CPU allocation and scheduling affect throughput."
        ]
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("shard")
    s.add_argument("--index", type=int, required=True)
    s.add_argument("--shards", type=int, default=8)
    s.add_argument("--per-shard", type=int, default=1000)
    s.add_argument("--output", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--shards", type=int, default=8)
    v.add_argument("--per-shard", type=int, default=1000)
    v.add_argument("--input-dir", required=True)
    v.add_argument("--output", required=True)
    a = p.parse_args()
    result = run_shard(a.index, a.shards, a.per_shard) if a.cmd == "shard" else verify(Path(a.input_dir), a.shards, a.per_shard)
    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
