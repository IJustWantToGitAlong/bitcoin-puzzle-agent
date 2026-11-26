"""Toy GLV decomposition and joint-multiplication checks on tiny j=0 curves.

This is an exhaustive algebra test over deliberately tiny prime-order groups.
It does not enumerate secp256k1 scalars, search for private keys, or use a QPU.
"""
from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def curve_points(p: int, b: int) -> list[tuple[int, int] | None]:
    if not is_prime(p) or p <= 3 or p % 3 != 1 or b % p == 0:
        raise ValueError("require prime p>3, p=1 mod 3, and nonzero b")
    return [None] + [
        (x, y)
        for x in range(p)
        for y in range(p)
        if (y * y - x**3 - b) % p == 0
    ]


def point_add(P, Q, p: int, b: int):
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if P == Q:
        if y1 % p == 0:
            return None
        slope = 3 * x1 * x1 * pow(2 * y1, -1, p) % p
    else:
        slope = (y2 - y1) * pow((x2 - x1) % p, -1, p) % p
    x3 = (slope * slope - x1 - x2) % p
    return x3, (slope * (x1 - x3) - y1) % p


def point_neg(P, p: int):
    return None if P is None else (P[0], (-P[1]) % p)


def scalar_mul(k: int, P, p: int, b: int):
    if k < 0:
        return scalar_mul(-k, point_neg(P, p), p, b)
    result = None
    addend = P
    while k:
        if k & 1:
            result = point_add(result, addend, p, b)
        addend = point_add(addend, addend, p, b)
        k >>= 1
    return result


def find_nontrivial_cube_root(p: int) -> int:
    if p % 3 != 1:
        raise ValueError("p must be 1 modulo 3")
    for g in range(2, p):
        beta = pow(g, (p - 1) // 3, p)
        if beta != 1:
            return beta
    raise ValueError("no nontrivial cube root found")


def find_glv_toy_curve(p: int, b: int) -> dict:
    points = curve_points(p, b)
    q = len(points)
    if not is_prime(q) or q % 3 != 1:
        raise ValueError("toy curve order must be prime and 1 modulo 3")
    beta = find_nontrivial_cube_root(p)
    if pow(beta, 3, p) != 1 or (beta * beta + beta + 1) % p != 0:
        raise AssertionError("field cube-root polynomial identity failed")
    P = points[1]
    phi_P = (beta * P[0] % p, P[1])
    lam = next((x for x in range(q) if scalar_mul(x, P, p, b) == phi_P), None)
    if lam is None or (lam * lam + lam + 1) % q != 0 or lam == 1:
        raise AssertionError("endomorphism eigenvalue identity failed")
    return {"p": p, "b": b, "q": q, "beta": beta, "beta_cubed_mod_p": pow(beta, 3, p),
        "beta_polynomial_residual": (beta * beta + beta + 1) % p,
        "lambda": lam, "P": P}


def decompose_toy_scalar(k: int, q: int, lam: int) -> tuple[int, int]:
    """Find a shortest small signed pair k1,k2 with k=k1+lambda*k2 mod q."""
    bound = math.isqrt(q)
    if bound * bound < q:
        bound += 1
    candidates = []
    for k1 in range(-bound, bound + 1):
        for k2 in range(-bound, bound + 1):
            if (k1 + lam * k2 - k) % q == 0:
                candidates.append(
                    (max(abs(k1), abs(k2)), abs(k1) + abs(k2),
                     abs(k1), abs(k2), k1, k2)
                )
    if not candidates:
        raise AssertionError("bounded toy decomposition did not cover residue")
    best = min(candidates)
    return best[-2], best[-1]


def binary_operation_counts(k: int) -> tuple[int, int]:
    """Return (doublings, additions) for left-to-right binary multiplication."""
    if k < 0:
        k = -k
    if k == 0:
        return 0, 0
    return k.bit_length() - 1, k.bit_count() - 1


def joint_mul_signed(k1: int, k2: int, P, Q, p: int, b: int):
    """Straus/Shamir joint multiplication with one signed P+Q table entry.

    The table precomputation is returned separately from online additions.
    """
    Ps = point_neg(P, p) if k1 < 0 else P
    Qs = point_neg(Q, p) if k2 < 0 else Q
    a, c = abs(k1), abs(k2)
    table = {
        1: Ps,
        2: Qs,
        3: point_add(Ps, Qs, p, b),
    }
    width = max(a.bit_length(), c.bit_length())
    result = None
    doublings = 0
    additions = 0
    for bit in range(width - 1, -1, -1):
        if result is not None:
            result = point_add(result, result, p, b)
            doublings += 1
        digit = ((a >> bit) & 1) | (((c >> bit) & 1) << 1)
        if digit:
            result = point_add(result, table[digit], p, b)
            additions += 1
    return result, doublings, additions, 1


def evaluate_curve(p: int, b: int) -> dict:
    curve = find_glv_toy_curve(p, b)
    q, beta, lam, P = curve["q"], curve["beta"], curve["lambda"], curve["P"]
    Q = (beta * P[0] % p, P[1])
    if scalar_mul(lam, P, p, b) != Q:
        raise AssertionError("phi(P) != lambda*P")
    rows = []
    naive_ops = glv_ops = naive_doubles = glv_doubles = 0
    naive_adds = glv_online_adds = glv_precompute_adds = 0
    max_component = 0
    for k in range(q):
        k1, k2 = decompose_toy_scalar(k, q, lam)
        max_component = max(max_component, abs(k1), abs(k2))
        lhs = scalar_mul(k, P, p, b)
        rhs = point_add(
            scalar_mul(k1, P, p, b),
            scalar_mul(k2, Q, p, b),
            p, b,
        )
        if lhs != rhs:
            raise AssertionError("toy GLV decomposition does not preserve point")
        joint, jd, ja, jp = joint_mul_signed(k1, k2, P, Q, p, b)
        if joint != lhs:
            raise AssertionError("joint multiplication disagrees with binary result")
        nd, na = binary_operation_counts(k)
        naive_doubles += nd
        naive_adds += na
        naive_ops += nd + na
        glv_doubles += jd
        glv_online_adds += ja
        glv_precompute_adds += jp
        glv_ops += jd + ja + jp
        rows.append({
            "toy_group_element": k,
            "k1": k1,
            "k2": k2,
            "max_component_bits": max(abs(k1).bit_length(), abs(k2).bit_length()),
            "naive_binary_bits": k.bit_length(),
            "decomposition_identity_verified": True,
            "joint_multiplication_verified": True,
        })
    return {
        **{key: curve[key] for key in ("p", "b", "q", "beta", "lambda")},
        "public_toy_generator": list(P),
        "automorphism_image": list(Q),
        "eigenvalue_polynomial_residual": (lam * lam + lam + 1) % q,
        "toy_group_elements_exhaustively_verified": q,
        "max_absolute_decomposition_component": max_component,
        "max_component_bits": max_component.bit_length(),
        "max_naive_scalar_bits": (q - 1).bit_length(),
        "naive_binary_operation_counts": {
            "doublings_total": naive_doubles,
            "additions_total": naive_adds,
            "group_operations_total": naive_ops,
            "average_group_operations_per_element": naive_ops / q,
        },
        "glv_joint_operation_counts": {
            "doublings_total": glv_doubles,
            "online_additions_total": glv_online_adds,
            "table_precompute_additions_total": glv_precompute_adds,
            "group_operations_total_including_precompute": glv_ops,
            "average_group_operations_per_element_including_precompute": glv_ops / q,
        },
        "toy_operation_reduction_percent": (
            100 * (naive_ops - glv_ops) / naive_ops if naive_ops else 0.0
        ),
        "per_element_checks": rows,
        "interpretation": (
            "Exhaustive toy-group algebra and classical point-operation simulation only. "
            "Operation counts are not reversible Toffoli/T counts or a quantum circuit estimate."
        ),
    }


def build_report() -> dict:
    curves = [evaluate_curve(7, 3), evaluate_curve(13, 2),
              evaluate_curve(31, 3), evaluate_curve(61, 2)]
    total_elements = sum(c["toy_group_elements_exhaustively_verified"] for c in curves)
    naive_total = sum(c["naive_binary_operation_counts"]["group_operations_total"] for c in curves)
    glv_total = sum(c["glv_joint_operation_counts"]["group_operations_total_including_precompute"] for c in curves)
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "exhaustive toy-curve GLV identity checks and classical joint-multiplication "
            "operation counts; no secp256k1 scalar enumeration, no key search, no QPU"
        ),
        "method": {
            "curves": "y^2 = x^3 + b over small prime fields with prime group order q congruent to 1 mod 3",
            "endomorphism": "phi(x,y) = (beta*x,y), where beta^3 = 1 and beta != 1",
            "field_root": "beta^3 = 1 and beta^2 + beta + 1 = 0 mod p",
            "eigenvalue": "phi(P) = [lambda]P, lambda^2 + lambda + 1 = 0 mod q",
            "decomposition": "k = k1 + lambda*k2 mod q, with bounded signed toy components",
            "decomposition_selection": "bounded exhaustive selection on the tiny toy group; not a production lattice reducer",
            "joint_method": "left-to-right Straus/Shamir two-scalar multiplication with a signed P+Q table entry",
            "table_accounting": "one P_signed+Q_signed precomputation addition is charged for every toy group element",
            "decomposition_arithmetic_cost_counted": False,
            "coverage": "every element of each deliberately tiny toy group is checked against ordinary binary multiplication",
        },
        "curves": curves,
        "aggregate": {
            "toy_groups": len(curves),
            "toy_group_elements_checked": total_elements,
            "mean_naive_group_operations_per_element_unweighted_by_curve": sum(c["naive_binary_operation_counts"]["average_group_operations_per_element"] for c in curves) / len(curves),
            "mean_glv_group_operations_per_element_unweighted_by_curve": sum(c["glv_joint_operation_counts"]["average_group_operations_per_element_including_precompute"] for c in curves) / len(curves),
            "mean_operation_reduction_percent_unweighted_by_curve": sum(c["toy_operation_reduction_percent"] for c in curves) / len(curves),
            "pooled_naive_group_operations_per_element": naive_total / total_elements,
            "pooled_glv_group_operations_per_element": glv_total / total_elements,
            "pooled_operation_reduction_percent": 100 * (naive_total - glv_total) / naive_total,
        },
        "limitations": [
            "The groups are tiny toy groups, not secp256k1 and not cryptographic instances.",
            "Exhaustive toy group-element checks are correctness tests, not a private-key or candidate-scalar search.",
            "The classical point-operation model is not a reversible circuit and omits coherent decomposition, QROM, uncomputation, ancillas, T-count, Toffoli count, depth, and fault tolerance.",
            "The toy operation comparison excludes the arithmetic cost of computing the decomposition; it includes one joint-table precomputation addition per element.",
            "No secp256k1 scalar values were enumerated or decomposed.",
            "No physical QPU jobs were submitted.",
        ],
        "safety": {
            "secp256k1_scalar_enumeration_performed": False,
            "private_key_material_generated_or_stored": False,
            "transactions_constructed_or_signed": False,
            "physical_qpu_jobs_submitted": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/toy_glv_decomposition.json"))
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if all(
        c["toy_group_elements_exhaustively_verified"] == c["q"] for c in report["curves"]
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
