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
START = 1 << 70
END = (1 << 71) - 1
CANDIDATES = END - START + 1
SECONDS_PER_YEAR_365_25 = 365.25 * 86400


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
    if analysis.get("expected_hash160_checks_under_uniform_key_assumption") != f"{expected.numerator // 2}.5":
        errors.append("analysis expected-check count inconsistent with (N+1)/2")

    if benchmark.get("benchmark_scope") != "fixed scalar=1 known-answer repetition; not a key search":
        errors.append("benchmark scope is missing or incorrectly described")
    if benchmark.get("known_answer", {}).get("passed") is not True:
        errors.append("benchmark known-answer vector did not pass")
    if benchmark.get("puzzle71_candidate_count") != str(CANDIDATES):
        errors.append("benchmark candidate count does not match analysis")
    if benchmark.get("expected_checks_under_uniform_key_assumption") != f"{expected.numerator // 2}.5":
        errors.append("benchmark expected-check count does not match exact interval")
    rate = benchmark.get("projection_using_best_measured_rate", {}).get("rate_checks_per_second")
    if not isinstance(rate, (int, float)) or isinstance(rate, bool) or rate <= 0:
        errors.append("benchmark projection rate is invalid")
    else:
        projection = benchmark["projection_using_best_measured_rate"]
        for name, checks in (("full_interval", CANDIDATES), ("expected_hit", float(expected))):
            values = projection.get(name, {})
            seconds = checks / rate
            years = seconds / SECONDS_PER_YEAR_365_25
            if abs(values.get("seconds", -1) - seconds) > max(1e-6, seconds * 1e-9):
                errors.append(f"{name} seconds projection is inconsistent")
            if abs(values.get("years_365_25d", -1) - years) > max(1e-6, years * 1e-9):
                errors.append(f"{name} 365.25-day-year projection is inconsistent")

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
    print("PASS: Puzzle #71 analysis, benchmark projections, and public-chain scope are internally consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
