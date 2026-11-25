"""Exact six-unit orbit and j=0 curve-automorphism checks; no key search or QPU use."""
from __future__ import annotations
import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

SECP256K1_P = 2**256 - 2**32 - 977
SECP256K1_B = 7
SECP256K1_N = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16)
SECP256K1_G = (
    int("79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798", 16),
    int("483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8", 16),
)
SECP256K1_LAMBDA = int("5363AD4CC05C30E0A5261C028812645A122E22EA20816678DF02967C1B23BD72", 16)


def expected_histogram(width):
    if isinstance(width, bool) or not isinstance(width, int) or not 1 <= width <= 9:
        raise ValueError("width must be an integer from 1 through 9")
    count = (4**width - 4) // 6
    return {1: 1, 3: 1, **({6: count} if count else {})}


def mul_omega(z, modulus):
    a, b = z
    return (-b % modulus, (a - b) % modulus)


def unit_orbit(z, modulus):
    orbit, current = set(), z
    for _ in range(3):
        a, b = current
        orbit.add(current)
        orbit.add((-a % modulus, -b % modulus))
        current = mul_omega(current, modulus)
    return frozenset(orbit)


def enumerate_orbits(width):
    expected = expected_histogram(width)
    modulus = 1 << width
    seen, sizes = set(), Counter()
    for a in range(modulus):
        for b in range(modulus):
            z = (a, b)
            if z in seen:
                continue
            orbit = unit_orbit(z, modulus)
            if seen.intersection(orbit):
                raise AssertionError("unit orbits overlap")
            seen.update(orbit)
            sizes[len(orbit)] += 1
    return {
        "width": width,
        "modulus": modulus,
        "ring_residues": modulus * modulus,
        "orbit_count": sum(sizes.values()),
        "orbit_size_histogram": {str(k): sizes[k] for k in sorted(sizes)},
        "expected_orbit_size_histogram": {str(k): expected[k] for k in sorted(expected)},
        "matches_formula": dict(sizes) == expected and len(seen) == modulus * modulus,
        "formula": "(4^W - 4)/6 + 2",
        "exceptional_orbit": "the three nonzero multiples of 2^(W-1) form one orbit of size 3",
    }


def find_beta(p):
    if p % 3 != 1:
        raise ValueError("p must be 1 modulo 3")
    for g in range(2, min(p, 1000)):
        beta = pow(g, (p - 1) // 3, p)
        if beta != 1 and pow(beta, 3, p) == 1:
            return beta
    raise ValueError("nontrivial cube root not found")


def add(P, Q, p, b):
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


def curve_points(p, b=1):
    if p <= 3 or p % 3 != 1 or b % p == 0:
        raise ValueError("toy curve requires p>3, p=1 mod 3, b nonzero")
    return [None] + [
        (x, y) for x in range(p) for y in range(p)
        if (y * y - x**3 - b) % p == 0
    ]


def apply_unit(P, k, sign, p, beta):
    if P is None:
        return None
    x, y = P
    return pow(beta, k, p) * x % p, sign * y % p


def verify_toy_curve(p, b=1):
    beta, points, checks, maps = find_beta(p), curve_points(p, b), 0, set()
    for k in range(3):
        for sign in (-1, 1):
            images = tuple(apply_unit(P, k, sign, p, beta) for P in points)
            if set(images) != set(points):
                raise AssertionError("unit map is not a permutation")
            for i, P in enumerate(points):
                for Q in points[i:]:
                    lhs = apply_unit(add(P, Q, p, b), k, sign, p, beta)
                    rhs = add(apply_unit(P, k, sign, p, beta),
                              apply_unit(Q, k, sign, p, beta), p, b)
                    if lhs != rhs:
                        raise AssertionError("unit map does not preserve addition")
                    checks += 1
            maps.add(images)
    return {
        "prime": p, "curve_b": b % p, "curve_points_including_infinity": len(points),
        "beta": beta, "beta_hex": hex(beta), "beta_cubed_mod_p": pow(beta, 3, p),
        "beta_squared_plus_beta_plus_one_mod_p": (beta * beta + beta + 1) % p,
        "automorphisms_checked": 6, "group_law_pairs_checked": checks,
        "distinct_maps": len(maps), "all_maps_are_group_automorphisms": len(maps) == 6,
    }


def scalar_mul(k, point, p, b):
    """Double-and-add for a fixed public test point and public eigenvalue."""
    result, addend = None, point
    while k:
        if k & 1:
            result = add(result, addend, p, b)
        addend = add(addend, addend, p, b)
        k >>= 1
    return result


def verify_secp256k1_endomorphism():
    """Check the known GLV eigenvalue identity on the public generator G."""
    beta, lam = find_beta(SECP256K1_P), SECP256K1_LAMBDA
    if (lam * lam + lam + 1) % SECP256K1_N:
        raise AssertionError("public lambda is not a root of x^2+x+1 modulo n")
    checks = []
    for k in range(3):
        for sign in (-1, 1):
            image = apply_unit(SECP256K1_G, k, sign, SECP256K1_P, beta)
            eigenvalue = sign * pow(lam, k, SECP256K1_N) % SECP256K1_N
            expected = scalar_mul(eigenvalue, SECP256K1_G, SECP256K1_P, SECP256K1_B)
            if image != expected:
                raise AssertionError("curve unit image does not match public eigenvalue")
            checks.append({"unit_power": k, "sign": sign, "eigenvalue_hex": hex(eigenvalue), "matches": True})
    return {
        "generator": "standard secp256k1 base point G (public curve constant)",
        "group_order_hex": hex(SECP256K1_N),
        "lambda_hex": hex(lam),
        "lambda_squared_plus_lambda_plus_one_mod_n": (lam * lam + lam + 1) % SECP256K1_N,
        "six_unit_images_checked": len(checks),
        "all_six_images_match_public_scalar_eigenvalues": True,
        "checks": checks,
        "interpretation": "The coordinate automorphism (beta*x, y) acts as multiplication by the public GLV eigenvalue lambda on the prime-order subgroup generated by G; lambda is a public endomorphism constant, not a private key.",
    }

def build_report():
    beta = find_beta(SECP256K1_P)
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "exact finite-ring orbit enumeration and algebraic automorphism checks; no cryptographic key search, no QPU execution",
        "source": "https://arxiv.org/abs/2611.31585",
        "eisenstein_unit_orbits": [enumerate_orbits(w) for w in range(1, 10)],
        "secp256k1_curve_automorphism": {
            "field_prime_hex": hex(SECP256K1_P), "curve": "y^2 = x^3 + 7 over F_p",
            "p_mod_3": SECP256K1_P % 3, "beta": beta, "beta_hex": hex(beta),
            "beta_squared_hex": hex(beta * beta % SECP256K1_P),
            "beta_cubed_mod_p": pow(beta, 3, SECP256K1_P),
            "beta_squared_plus_beta_plus_one_mod_p": (beta * beta + beta + 1) % SECP256K1_P,
            "maps": "(x,y) -> (beta^k*x, +/- y), k in {0,1,2}; identity maps to itself",
            "proof_basis": "beta^3=1 preserves the curve equation; each nonsingular map fixes infinity and is therefore a group automorphism",
            "toy_exhaustive_checks": [verify_toy_curve(p) for p in (7, 13, 19, 31)],
        },
        "secp256k1_public_glv_eigenvalue_check": verify_secp256k1_endomorphism(),
        "paper_window_counts": {
            "W8_exponent_bits": 16, "W8_ring_residues": 65536, "W8_orbits": 10924,
            "W8_signed_half_table_points": 32768,
            "W8_unit_orbit_table_reduction_vs_signed_percent": 66.662598,
            "W9_exponent_bits": 18, "W9_ring_residues": 262144, "W9_orbits": 43692,
            "W9_signed_half_table_points": 131072,
            "W9_unit_orbit_table_reduction_vs_signed_percent": 66.665649,
            "warning": "Table-entry reduction is not gate reduction; the paper reports about 4.5% lower complete W=8 window Toffoli cost because point-addition arithmetic dominates.",
        },
        "safety": {
            "private_key_or_candidate_scalar_search_performed": False,
            "private_key_material_generated_or_stored": False,
            "transactions_constructed_or_signed": False,
            "physical_qpu_jobs_submitted": False,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/unit_orbit_window.json"))
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if all(r["matches_formula"] for r in report["eisenstein_unit_orbits"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
