"""Cross-check generated Puzzle #71 research reports for arithmetic consistency.

Reads only public metadata and benchmark reports. It never derives or searches keys.
"""
from __future__ import annotations
import argparse
import json
from fractions import Fraction
from pathlib import Path

ADDRESS = "1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU"
HASH160 = "f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8"
PUBLIC_VECTOR = {
    "scalar": "1 (public test vector only)",
    "compressed_public_key": "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798",
    "hash160": "751e76e8199196d454941c45d1b3a323f1433bd6",
}
START = 1 << 70
END = (1 << 71) - 1
CANDIDATES = END - START + 1
SECONDS_PER_YEAR_365_25 = 365.25 * 86400


def _close(actual: object, expected: float, *, relative: float = 1e-6) -> bool:
    if not isinstance(actual, (int, float)) or isinstance(actual, bool):
        return False
    return abs(float(actual) - expected) <= max(1e-6, abs(expected) * relative)


def verify_reports(analysis: dict, benchmark: dict, chain: dict) -> list[str]:
    errors = []
    if analysis.get("puzzle_id") != 71 or analysis.get("address") != ADDRESS:
        errors.append("analysis target identity mismatch")
    if analysis.get("hash160") != HASH160 or analysis.get("published_hash160_matches") is not True:
        errors.append("analysis HASH160 mismatch")
    try:
        start = int(analysis["range_start_hex"], 16)
        end = int(analysis["range_end_hex"], 16)
        count = int(analysis["candidate_count_exact"])
        expected = Fraction(count + 1, 2)
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        errors.append("analysis range/count fields invalid")
        return errors
    if (start, end, count) != (START, END, CANDIDATES):
        errors.append("analysis interval does not equal the exact Puzzle #71 interval")
    expected_text = f"{expected.numerator // 2}.5"
    if analysis.get("expected_hash160_checks_under_uniform_key_assumption") != expected_text:
        errors.append("analysis expected-check count inconsistent with (N+1)/2")

    if benchmark.get("benchmark_scope") != "fixed scalar=1 known-answer repetition; not a key search":
        errors.append("benchmark scope is missing or incorrectly described")
    known = benchmark.get("known_answer")
    if not isinstance(known, dict) or known.get("passed") is not True:
        errors.append("benchmark known-answer vector did not pass")
    elif any(known.get(key) != value for key, value in PUBLIC_VECTOR.items()):
        errors.append("benchmark known-answer vector does not match the fixed public scalar=1 vector")
    if benchmark.get("puzzle71_candidate_count") != str(CANDIDATES):
        errors.append("benchmark candidate count does not match analysis")
    if benchmark.get("expected_checks_under_uniform_key_assumption") != expected_text:
        errors.append("benchmark expected-check count does not match exact interval")

    measurements = benchmark.get("measurements")
    measured_rates: dict[int, list[float]] = {}
    if not isinstance(measurements, list) or not measurements:
        errors.append("benchmark measurements are missing")
    else:
        for index, item in enumerate(measurements):
            if not isinstance(item, dict):
                errors.append(f"benchmark measurement {index} is malformed")
                continue
            workers, checks, elapsed, reported = (
                item.get("workers"), item.get("checks"),
                item.get("elapsed_seconds"), item.get("checks_per_second")
            )
            if (not isinstance(workers, int) or isinstance(workers, bool) or workers <= 0
                    or not isinstance(checks, int) or isinstance(checks, bool) or checks <= 0
                    or not isinstance(elapsed, (int, float)) or isinstance(elapsed, bool) or elapsed <= 0):
                errors.append(f"benchmark measurement {index} has invalid workers/checks/elapsed")
                continue
            computed = checks / elapsed
            if not _close(reported, computed):
                errors.append(f"benchmark measurement {index} rate does not match checks/elapsed")
                continue
            measured_rates.setdefault(workers, []).append(float(reported))

    projection = benchmark.get("projection_using_best_measured_rate", {})
    rate = projection.get("rate_checks_per_second") if isinstance(projection, dict) else None
    best_rate = max((value for values in measured_rates.values() for value in values), default=None)
    if best_rate is None:
        errors.append("no valid measured benchmark rate is available for projection")
    elif not _close(rate, best_rate):
        errors.append("projection rate is not the best measured checks-per-second rate")
    elif isinstance(projection, dict):
        for name, checks in (("full_interval", CANDIDATES), ("expected_hit", float(expected))):
            values = projection.get(name, {})
            seconds = checks / best_rate
            years = seconds / SECONDS_PER_YEAR_365_25
            if not isinstance(values, dict) or not _close(values.get("seconds"), seconds) or not _close(values.get("years_365_25d"), years):
                errors.append(f"{name} projection is inconsistent with the best measured rate")

    if 1 in measured_rates and 4 in measured_rates:
        speedup = max(measured_rates[4]) / max(measured_rates[1])
        if not _close(benchmark.get("parallel_speedup"), speedup, relative=1e-3):
            errors.append("parallel speedup is inconsistent with the one-worker/four-worker measurements")

    if chain.get("address") != ADDRESS:
        errors.append("chain status address mismatch")
    if chain.get("private_key_search_performed") is not False:
        errors.append("chain monitor must explicitly state no private-key search was performed")
    if chain.get("transaction_constructed_or_signed") is not False:
        errors.append("chain monitor must explicitly state no transaction was constructed or signed")
    if chain.get("global_public_key_status") != "not_assessed":
        errors.append("chain monitor must not overstate global public-key discovery")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", type=Path, default=Path("reports/puzzle71_analysis.json"))
    parser.add_argument("--benchmark", type=Path, default=Path("reports/puzzle71_benchmark.json"))
    parser.add_argument("--chain", type=Path, default=Path("reports/puzzle71_chain_status.json"))
    args = parser.parse_args()
    reports = [json.loads(path.read_text(encoding="utf-8")) for path in (args.analysis, args.benchmark, args.chain)]
    errors = verify_reports(*reports)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: Puzzle #71 target, fixed public vector, measured rates, projections, and public-chain scope are internally consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
