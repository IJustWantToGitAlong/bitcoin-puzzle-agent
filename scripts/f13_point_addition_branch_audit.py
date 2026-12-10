"""Exhaustive classical branch partition for the F13 toy-curve point adder.

This is a control-flow specification and audit, not a reversible selector
circuit. It partitions every ordered pair in E(F_13) for y^2=x^3+2 into
mutually exclusive affine-addition cases.
"""
from __future__ import annotations

from collections import Counter
from scripts.toy_eisenstein_ring_qrom import curve_points, point_add

FIELD = 13
CURVE_B = 2
EXPECTED_GROUP_SIZE = 19

BRANCHES = (
    "identity_left",
    "identity_right",
    "distinct_x",
    "doubling",
    "inverse_pair",
)


def classify_pair(p, q) -> str:
    """Return the unique mathematically valid branch for a canonical pair."""
    if p is None:
        return "identity_left"
    if q is None:
        return "identity_right"
    if p[0] != q[0]:
        return "distinct_x"
    if (p[1] + q[1]) % FIELD == 0:
        return "inverse_pair"
    if p == q and p[1] % FIELD != 0:
        return "doubling"
    raise ValueError(f"same-x pair is neither equal nor inverse: P={p}, Q={q}")


def audit_branch_partition() -> dict[str, object]:
    """Exhaustively partition all 19^2 ordered group pairs and cross-check sums."""
    group = curve_points(FIELD, CURVE_B)
    if len(group) != EXPECTED_GROUP_SIZE or len(set(group)) != EXPECTED_GROUP_SIZE:
        raise AssertionError("unexpected F13 curve group cardinality")

    counts: Counter[str] = Counter()
    examples: dict[str, list] = {name: [] for name in BRANCHES}
    checked = 0
    for p in group:
        for q in group:
            branch = classify_pair(p, q)
            if branch not in BRANCHES:
                raise AssertionError(f"unknown branch {branch}")
            result = point_add(p, q, FIELD, CURVE_B)
            if branch == "identity_left" and result != q:
                raise AssertionError("left identity branch disagrees with group law")
            if branch == "identity_right" and result != p:
                raise AssertionError("right identity branch disagrees with group law")
            if branch == "distinct_x" and result is None:
                raise AssertionError("distinct-x branch unexpectedly returned infinity")
            if branch == "doubling" and result != point_add(p, p, FIELD, CURVE_B):
                raise AssertionError("doubling branch disagrees with reference")
            if branch == "inverse_pair" and result is not None:
                raise AssertionError("inverse-pair branch must return infinity")
            counts[branch] += 1
            if len(examples[branch]) < 3:
                examples[branch].append({"P": p, "Q": q, "sum": result})
            checked += 1

    if checked != EXPECTED_GROUP_SIZE ** 2:
        raise AssertionError("branch audit did not cover every ordered pair")
    if set(counts) != set(BRANCHES):
        raise AssertionError("branch partition omitted a branch")
    if sum(counts.values()) != checked:
        raise AssertionError("branch counts do not sum to total cases")

    return {
        "classification": "classical exhaustive branch-partition audit; not a reversible circuit",
        "curve": "y^2 = x^3 + 2 over F_13",
        "group_size_including_infinity": len(group),
        "ordered_pairs_checked": checked,
        "branch_counts": {name: counts[name] for name in BRANCHES},
        "branch_examples": examples,
        "branches_mutually_exclusive_and_exhaustive": True,
        "all_sums_checked_against_independent_classical_group_law": True,
        "reversible_selector_built": False,
        "physical_qpu_used": False,
        "scope_limit": "classical control-flow specification only; no quantum selector or full point-adder oracle",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(audit_branch_partition(), indent=2, sort_keys=True))
