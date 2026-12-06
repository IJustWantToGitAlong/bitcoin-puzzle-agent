"""Exhaustive branch audit for affine addition on the tiny F17 curve.

This is a classical branch-coverage audit, not a reversible circuit.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts.toy_elliptic_curve import ToyCurve
except ModuleNotFoundError:
    from toy_elliptic_curve import ToyCurve

P = 17
A = 1
B = 4
CURVE = ToyCurve(P, A, B)
BRANCHES = (
    "identity",
    "distinct_x",
    "doubling",
    "inverse_pair",
    "order_two_doubling",
)


def classify_pair(left, right) -> dict:
    """Classify a valid ordered pair without attempting an invalid inversion."""
    if not CURVE.is_on_curve(left) or not CURVE.is_on_curve(right):
        raise ValueError("both inputs must be valid points on the F17 curve")

    if left is None or right is None:
        branch = "identity"
        denominator = None
        numerator = None
    else:
        x1, y1 = left
        x2, y2 = right
        if left == right and y1 == 0:
            branch = "order_two_doubling"
            denominator = 0
            numerator = 0
        elif x1 == x2 and (y1 + y2) % P == 0:
            branch = "inverse_pair"
            denominator = 0
            numerator = None
        elif left == right:
            branch = "doubling"
            denominator = (2 * y1) % P
            numerator = (3 * x1 * x1 + A) % P
        else:
            branch = "distinct_x"
            denominator = (x2 - x1) % P
            numerator = (y2 - y1) % P

    result = CURVE.add(left, right)
    if not CURVE.is_on_curve(result):
        raise AssertionError("classical point addition returned an invalid point")

    slope_result = None
    inverse_attempted = False
    if branch in ("distinct_x", "doubling"):
        if denominator is None or denominator == 0:
            raise AssertionError("regular affine branch has a zero denominator")
        inverse_attempted = True
        slope_result = numerator * pow(denominator, -1, P) % P
        x1, y1 = left
        x2, _ = right
        expected_x = (slope_result * slope_result - x1 - x2) % P
        expected_y = (slope_result * (x1 - expected_x) - y1) % P
        if result != (expected_x, expected_y):
            raise AssertionError("affine slope formula disagrees with reference group law")

    return {
        "branch": branch,
        "denominator": denominator,
        "numerator": numerator,
        "slope": slope_result,
        "inverse_attempted": inverse_attempted,
        "result": None if result is None else list(result),
    }


def build_report() -> dict:
    points = [None] + [
        (x, y)
        for x in range(P)
        for y in range(P)
        if (y * y - (x**3 + A * x + B)) % P == 0
    ]
    counts = Counter()
    examples = {}
    regular_denominators_nonzero = True
    regular_formulas_exact = True
    results_on_curve = True
    regular_inverse_attempts = 0
    zero_denominator_inverse_attempts = 0
    cases = 0

    for left in points:
        for right in points:
            detail = classify_pair(left, right)
            branch = detail["branch"]
            counts[branch] += 1
            cases += 1
            examples.setdefault(branch, {
                "left": None if left is None else list(left),
                "right": None if right is None else list(right),
                **detail,
            })
            if detail["inverse_attempted"]:
                regular_inverse_attempts += 1
                if detail["denominator"] == 0:
                    zero_denominator_inverse_attempts += 1
            if branch in ("distinct_x", "doubling"):
                regular_denominators_nonzero &= detail["denominator"] not in (None, 0)
                expected = CURVE.add(left, right)
                regular_formulas_exact &= (
                    None if expected is None else list(expected)
                ) == detail["result"]
            results_on_curve &= CURVE.is_on_curve(
                None if detail["result"] is None else tuple(detail["result"])
            )

    expected_counts = {
        "identity": 27,
        "distinct_x": 144,
        "doubling": 12,
        "inverse_pair": 12,
        "order_two_doubling": 1,
    }
    if dict(counts) != expected_counts or cases != 196:
        raise AssertionError(f"unexpected affine branch partition: {dict(counts)}")

    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "exhaustive classical branch audit; not a reversible circuit or quantum execution",
        "curve": {
            "equation": "y^2 = x^3 + x + 4 (mod 17)",
            "field_prime": P,
            "group_elements_including_infinity": len(points),
            "ordered_pairs": cases,
        },
        "branch_counts": {name: counts[name] for name in BRANCHES},
        "representative_cases": examples,
        "verification": {
            "all_ordered_pairs_classified": cases == len(points) ** 2,
            "branch_counts_match_expected_partition": dict(counts) == expected_counts,
            "all_regular_affine_denominators_nonzero": regular_denominators_nonzero,
            "all_regular_slope_formulas_match_group_law": regular_formulas_exact,
            "all_results_on_curve_or_infinity": results_on_curve,
            "regular_inverse_attempts": regular_inverse_attempts,
            "zero_denominator_inverse_attempts": zero_denominator_inverse_attempts,
            "zero_denominator_cases_never_inverted": zero_denominator_inverse_attempts == 0,
        },
        "limitations": [
            "This audits classical branch coverage and formula boundaries only.",
            "It does not synthesize reversible field inversion or affine point addition.",
            "It does not establish coherent phase correctness, clean ancillas, or a Shor implementation.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = build_report()
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    checks = report["verification"]
    boolean_checks_pass = all(
        value for value in checks.values() if type(value) is bool
    )
    counters_match = (
        checks["regular_inverse_attempts"] == 156
        and checks["zero_denominator_inverse_attempts"] == 0
    )
    if not boolean_checks_pass or not counters_match:
        raise SystemExit("F17 affine branch audit failed")


if __name__ == "__main__":
    main()
