"""Benchmark secp256k1 + HASH160 throughput on a fixed public test vector.

This intentionally repeats scalar=1. It does NOT enumerate candidate scalars,
scan Puzzle #71's interval, or produce/store private-key material.
"""
import argparse
import hashlib
import json
import multiprocessing as mp
import os
from fractions import Fraction
import time
from datetime import datetime, timezone
from pathlib import Path

from coincurve import PrivateKey

TEST_SCALAR = 1
EXPECTED_COMPRESSED_PUBKEY = "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"
EXPECTED_HASH160 = "751e76e8199196d454941c45d1b3a323f1433bd6"
PUZZLE71_CANDIDATES = 1 << 70


def expected_candidate_checks(candidate_count):
    """Exact random-order expected position of one uniformly located target."""
    return Fraction(candidate_count + 1, 2)


def format_expected_checks(value):
    if value.denominator == 1:
        return str(value.numerator)
    if value.denominator == 2:
        return f"{value.numerator // 2}.5"
    return f"{value.numerator}/{value.denominator}"


def one_check():
    pubkey = PrivateKey.from_int(TEST_SCALAR).public_key.format(compressed=True)
    digest = hashlib.new("ripemd160", hashlib.sha256(pubkey).digest()).digest()
    return pubkey.hex(), digest.hex()


def _worker(seconds, start_event, ready_pipe, result_pipe):
    ready_pipe.send(True)
    ready_pipe.close()
    start_event.wait()
    deadline = time.perf_counter() + seconds
    count = 0
    while time.perf_counter() < deadline:
        one_check()
        count += 1
    result_pipe.send(count)
    result_pipe.close()


def measure(seconds, workers):
    ctx = mp.get_context("spawn")
    event = ctx.Event()
    processes = []
    receivers = []
    for _ in range(workers):
        parent_recv, child_send = ctx.Pipe(duplex=False)
        child_recv, parent_send = ctx.Pipe(duplex=False)
        process = ctx.Process(
            target=_worker,
            args=(seconds, event, child_send, parent_send),
        )
        process.start()
        child_send.close()
        parent_send.close()
        processes.append(process)
        receivers.append((parent_recv, child_recv))

    # Wait until every process has started before timing the measured section.
    for ready_recv, _ in receivers:
        if not ready_recv.recv():
            raise RuntimeError("Benchmark worker failed to initialize.")
        ready_recv.close()
    start = time.perf_counter()
    event.set()
    for process in processes:
        process.join()
        if process.exitcode != 0:
            raise RuntimeError(f"Benchmark worker exited with {process.exitcode}.")
    elapsed = time.perf_counter() - start
    total = 0
    for _, count_recv in receivers:
        total += count_recv.recv()
        count_recv.close()
    return {
        "workers": workers,
        "elapsed_seconds": round(elapsed, 6),
        "checks": total,
        "checks_per_second": round(total / elapsed, 3),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=3.0)
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--output", default="reports/puzzle71_benchmark.json")
    args = parser.parse_args()
    if args.seconds <= 0 or args.max_workers < 1:
        parser.error("--seconds and --max-workers must be positive")

    pubkey, hash160 = one_check()
    if pubkey != EXPECTED_COMPRESSED_PUBKEY or hash160 != EXPECTED_HASH160:
        raise AssertionError("secp256k1/HASH160 known-answer test failed")

    available = os.cpu_count() or 1
    worker_counts = sorted(set([1, min(args.max_workers, available)]))
    measurements = [measure(args.seconds, n) for n in worker_counts]
    best = max(m["checks_per_second"] for m in measurements)
    single = next(m["checks_per_second"] for m in measurements if m["workers"] == 1)
    expected = expected_candidate_checks(PUZZLE71_CANDIDATES)

    def projection(checks):
        seconds = checks / best
        return {
            "seconds": seconds,
            "days": seconds / 86400,
            "years_365_25d": seconds / (365.25 * 86400),
        }

    result = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "benchmark_scope": "fixed scalar=1 known-answer repetition; not a key search",
        "known_answer": {
            "scalar": "1 (public test vector only)",
            "compressed_public_key": pubkey,
            "hash160": hash160,
            "passed": True,
        },
        "host_cpu_count_reported": available,
        "measurements": measurements,
        "parallel_speedup": round(best / single, 3) if single else None,
        "puzzle71_candidate_count": str(PUZZLE71_CANDIDATES),
        "expected_checks_under_uniform_key_assumption": format_expected_checks(expected),
        "expected_checks_formula": "(N+1)/2",
        "projection_using_best_measured_rate": {
            "rate_checks_per_second": best,
            "full_interval": projection(PUZZLE71_CANDIDATES),
            "expected_hit": projection(expected),
        },
        "limitations": [
            "This repeats one fixed public test vector; it does not enumerate or search Puzzle #71 candidates.",
            "Projection assumes measured per-candidate cost is representative across the interval.",
            "A short benchmark is sensitive to CPU frequency, thermal limits, virtualization, and host contention.",
            "Parallel scaling is measured only for the worker counts reported here.",
            "No GPU throughput is measured; no wallet, secret, or transaction is accessed."
        ],
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
