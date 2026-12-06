"""Exhaustive affine-addition branch partition for the W=2 F13 Eisenstein curve.

This is a classical branch-domain audit, not a reversible point-adder. It
establishes the exact finite-input cases that the reversible circuit must
cover and confirms that the prime-order group has no order-two point.
"""
from __future__ import annotations

from collections import Counter

from scripts.toy_eisenstein_ring_qrom import CURVES, curve_points, point_add


def audit_f13_branches() -> dict[str, object]:
    cfg = CURVES[2]
    p, b, q = cfg["field_prime"], cfg["curve_b"], cfg["group_order"]
    points = curve_points(p, b)
    if len(points) != q:
        raise AssertionError("F13 curve point count does not match q=19")

    counts: Counter[str] = Counter()
    denominators = []
    order_two = []
    for P in points:
        for Q in points:
            if P is None or Q is None:
                branch = "identity"
            elif P[0] != Q[0]:
                branch = "distinct_x"
                denominators.append((Q[0] - P[0]) % p)
            elif (P[1] + Q[1]) % p == 0:
                branch = "inverse_pair"
            elif P == Q:
                branch = "doubling"
                denominators.append((2 * P[1]) % p)
            else:
                raise AssertionError(f"unclassified equal-x pair: {P}, {Q}")
            counts[branch] += 1

    order_two = [P for P in points if P is not None and P[1] % p == 0]
    if order_two:
        raise AssertionError(f"unexpected order-two points on prime-order group: {order_two}")
    if any(d == 0 for d in denominators):
        raise AssertionError("ordinary affine branch contains a zero denominator")

    expected = {
        "identity": 37,
        "distinct_x": 288,
        "doubling": 18,
        "inverse_pair": 18,
    }
    actual = {name: counts[name] for name in expected}
    if actual != expected:
        raise AssertionError(f"F13 branch partition mismatch: {actual}")
    if sum(actual.values()) != q * q:
        raise AssertionError("branch partition does not cover every ordered group pair")

    return {
        "classification": "exhaustive classical F13 affine-addition branch-domain audit",
        "curve": "y^2 = x^3 + 2 mod 13",
        "group_order": q,
        "group_elements_including_infinity": len(points),
        "ordered_group_pairs_checked": len(points) ** 2,
        "branch_counts": actual,
        "finite_points_checked": len(points) - 1,
        "order_two_points": order_two,
        "ordinary_branch_denominators_checked": len(denominators),
        "all_ordinary_denominators_nonzero": True,
        "all_pairs_classified_exactly_once": True,
        "lookup_table_used_for_circuit": False,
        "scope_limit": "classical branch audit only; not a reversible affine point-addition circuit",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(audit_f13_branches(), indent=2, sort_keys=True))
