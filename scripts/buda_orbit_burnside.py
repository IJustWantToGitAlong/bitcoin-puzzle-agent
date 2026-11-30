"""Closed-form Burnside orbit count for the six Eisenstein-unit maps."""
from __future__ import annotations
import argparse
import json
from math import gcd

def orbit_count(modulus: int) -> int:
    """Return the exact number of C6-orbits on (Z/modulus Z)^2."""
    if isinstance(modulus, bool) or not isinstance(modulus, int) or modulus < 1:
        raise ValueError("modulus must be a positive integer")
    numerator = modulus * modulus + gcd(modulus, 2) ** 2 + 2 * gcd(modulus, 3) + 2
    if numerator % 6:
        raise ArithmeticError("Burnside numerator is unexpectedly not divisible by six")
    return numerator // 6

def fixed_point_counts(modulus: int) -> dict[str, int]:
    """Fixed-point counts for I, -I, A, -A, A^2, -A^2."""
    if isinstance(modulus, bool) or not isinstance(modulus, int) or modulus < 1:
        raise ValueError("modulus must be a positive integer")
    return {
        "I": modulus * modulus,
        "-I": gcd(modulus, 2) ** 2,
        "A": gcd(modulus, 3),
        "-A": 1,
        "A^2": gcd(modulus, 3),
        "-A^2": 1,
    }

def orbit_size_histogram(modulus: int) -> dict[int, int]:
    """Return counts of C6-orbits by size (1, 2, 3, or 6)."""
    if isinstance(modulus, bool) or not isinstance(modulus, int) or modulus < 1:
        raise ValueError("modulus must be a positive integer")
    fixed_order_2 = gcd(modulus, 2) ** 2
    fixed_order_3 = gcd(modulus, 3)
    # E_d counts points whose stabilizer has exactly order d.
    exact_stabilizer_6 = 1
    exact_stabilizer_3 = fixed_order_3 - exact_stabilizer_6
    exact_stabilizer_2 = fixed_order_2 - exact_stabilizer_6
    exact_stabilizer_1 = (
        modulus * modulus - exact_stabilizer_2
        - exact_stabilizer_3 - exact_stabilizer_6
    )
    point_counts = {
        1: exact_stabilizer_6,
        2: exact_stabilizer_3,
        3: exact_stabilizer_2,
        6: exact_stabilizer_1,
    }
    if any(count < 0 or count % size for size, count in point_counts.items()):
        raise ArithmeticError("stabilizer counts do not partition into integral orbits")
    return {size: count // size for size, count in point_counts.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modulus", type=int, required=True)
    args = parser.parse_args()
    counts = fixed_point_counts(args.modulus)
    print(json.dumps({
        "modulus": args.modulus,
        "fixed_point_counts": counts,
        "orbit_count": orbit_count(args.modulus),
        "orbit_size_histogram": {str(k): v for k, v in orbit_size_histogram(args.modulus).items()},
        "method": "Burnside fixed-point average",
        "scientific_claim": "closed-form verification only; not a new theorem",
    }, indent=2))

if __name__ == "__main__":
    main()