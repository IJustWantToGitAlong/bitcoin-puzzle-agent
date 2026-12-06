"""Exhaustive disjoint branch partition for complete F17 point addition.

This is a classical selector audit, not a reversible circuit. It checks that
the four intended mutually exclusive predicates partition every ordered pair
in the 14-element group for y^2=x^3+x+4 mod 17. The equal-x inverse branch
includes the order-two point (3,0) doubled to infinity.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

try:
    from scripts.toy_elliptic_curve import ToyCurve
except ModuleNotFoundError:
    from toy_elliptic_curve import ToyCurve

Point = tuple[int, int] | None
BRANCHES = ("identity", "distinct_x", "doubling", "equal_x_inverse")


def classify_pair(curve: ToyCurve, p: Point, q: Point) -> str:
    if p is None or q is None:
        return "identity"
    if p[0] != q[0]:
        return "distinct_x"
    if q == curve.negate(p):
        return "equal_x_inverse"
    if p == q and p[1] != 0:
        return "doubling"
    raise AssertionError(f"unclassified valid same-x pair P={p}, Q={q}")


def validate_partition() -> dict[str, object]:
    curve = ToyCurve(17, 1, 4)
    finite = [(x, y) for x in range(17) for y in range(17) if curve.is_on_curve((x, y))]
    group: list[Point] = [None, *finite]
    counts: Counter[str] = Counter()
    assignments: dict[tuple[Point, Point], str] = {}
    for p in group:
        for q in group:
            branch = classify_pair(curve, p, q)
            if branch not in BRANCHES:
                raise AssertionError(f"unexpected branch {branch}")
            if (p, q) in assignments:
                raise AssertionError(f"duplicate branch assignment for {(p, q)}")
            assignments[(p, q)] = branch
            counts[branch] += 1
    expected = {"identity": 27, "distinct_x": 144, "doubling": 12, "equal_x_inverse": 13}
    normalized = {branch: counts[branch] for branch in BRANCHES}
    if normalized != expected:
        raise AssertionError(f"branch partition mismatch: {normalized} != {expected}")
    if len(assignments) != 196 or sum(normalized.values()) != 196:
        raise AssertionError("branch predicates do not cover all 196 ordered group pairs")
    order_two = (3, 0)
    if classify_pair(curve, order_two, order_two) != "equal_x_inverse":
        raise AssertionError("order-two doubling must be owned by equal-x inverse branch")
    return {
        "classification": "classical exhaustive branch-selector audit; not a reversible circuit",
        "curve": "y^2 = x^3 + x + 4 mod 17",
        "group_order": len(group),
        "ordered_pairs": len(assignments),
        "branch_counts": normalized,
        "branch_predicates_pairwise_disjoint": True,
        "branch_predicates_exhaustive": True,
        "order_two_point": [3, 0],
        "order_two_branch": "equal_x_inverse",
        "standalone_order_two_toggle_must_not_be_composed_with_equal_x_branch": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = validate_partition()
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
