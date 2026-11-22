"""Generic odd-only signed window recoding used in quantum resource research.

This handles isolated integer windows only. It does not enumerate candidate
private keys, perform elliptic-curve operations, or search a cryptographic keyspace.
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def recode_odd_window(value: int, width: int) -> dict:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("value must be an integer")
    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
        raise ValueError("width must be a positive integer")
    if not 0 <= value < (1 << width):
        raise ValueError("value is outside the selected window")

    msb = (value >> (width - 1)) & 1
    sign = msb ^ 1  # centered digit is negative when original MSB is 0
    low_mask = (1 << (width - 1)) - 1
    low_bits = value & low_mask
    address = low_bits if sign == 0 else low_mask - low_bits
    odd_magnitude = 2 * address + 1
    digit = -odd_magnitude if sign else odd_magnitude
    centered = value - (1 << (width - 1))

    # Algebraic invariant: the encoded digit is exactly 2*centered + 1.
    if digit != 2 * centered + 1:
        raise AssertionError("odd recoding identity failed")
    return {"sign": sign, "address": address, "digit": digit, "centered": centered}


def recode_centered_signed_window(value: int, width: int) -> dict:
    """Map a centered window to sign, half-table address, and zero flag."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("value must be an integer")
    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
        raise ValueError("width must be a positive integer")
    if not 0 <= value < (1 << width):
        raise ValueError("value is outside the selected window")

    half = 1 << (width - 1)
    centered = value - half
    sign = int(centered < 0)
    magnitude = abs(centered)
    zero = centered == 0
    address = 0 if zero else magnitude - 1
    if address >= half:
        raise AssertionError("signed half-table address out of range")
    decoded = 0 if zero else (-magnitude if sign else magnitude)
    if decoded != centered:
        raise AssertionError("centered signed recoding identity failed")
    return {"sign": sign, "address": address, "zero": zero, "magnitude": magnitude, "centered": centered}


def build_report(width: int = 16, toy_group_order: int = 65537, toy_base: int = 12345) -> dict:
    if width < 1:
        raise ValueError("width must be >= 1")
    if toy_group_order <= 2 or toy_group_order % 2 == 0:
        raise ValueError("toy_group_order must be odd and > 2")
    if not 0 <= toy_base < toy_group_order:
        raise ValueError("toy_base must be in range of toy group")
    inv2 = pow(2, -1, toy_group_order)
    half_base = toy_base * inv2 % toy_group_order
    seen = set()
    signed_seen = set()
    translation_checks = 0
    signed_translation_checks = 0
    half = 1 << (width - 1)
    signed_offset = half * toy_base % toy_group_order
    for value in range(1 << width):
        signed = recode_centered_signed_window(value, width)
        signed_code = (signed["sign"], signed["address"], signed["zero"])
        if signed_code in signed_seen:
            raise AssertionError("centered signed encoding is not bijective")
        signed_seen.add(signed_code)
        signed_lhs = signed["centered"] * toy_base % toy_group_order
        signed_rhs = (value * toy_base - signed_offset) % toy_group_order
        if signed_lhs != signed_rhs:
            raise AssertionError("centered signed fixed-offset identity failed")
        signed_translation_checks += 1

        rec = recode_odd_window(value, width)
        code = (rec["sign"], rec["address"])
        if code in seen:
            raise AssertionError("odd encoding is not bijective")
        seen.add(code)
        lhs = rec["digit"] * half_base % toy_group_order
        rhs = (rec["centered"] * toy_base + half_base) % toy_group_order
        if lhs != rhs:
            raise AssertionError("toy-group fixed-translation identity failed")
        translation_checks += 1
    addresses = 1 << (width - 1)
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "generic window-recoding algebra and toy-group simulation; not an elliptic-curve circuit or key search",
        "window_width": width,
        "windows_tested": 1 << width,
        "distinct_sign_address_pairs": len(seen),
        "address_count_per_sign": addresses,
        "odd_digit_min": -(1 << width) + 1,
        "odd_digit_max": (1 << width) - 1,
        "all_digits_odd": True,
        "all_encodings_unique": len(seen) == 1 << width,
        "centered_signed_half_table": {
            "full_unsigned_table_entries": 1 << width,
            "signed_half_table_entries": addresses,
            "table_reduction_fraction": 0.5,
            "distinct_sign_address_zero_codes": len(signed_seen),
            "fixed_offset_identity_checks": signed_translation_checks,
            "identity": "centered * base == value * base - 2^(width-1) * base mod toy_group_order",
            "fixed_offset_per_window": "2^(width-1) * base",
            "zero_digit_requires_enable_control": True,
        },
        "toy_group": {"order": toy_group_order, "base": toy_base, "half_base": half_base},
        "fixed_translation_identity_checks": translation_checks,
        "identity": "odd_digit * (2^-1 * base) == centered * base + (2^-1 * base) mod toy_group_order",
        "fixed_offset_per_window": "half_base = (2^-1 mod order) * base",
        "limitations": [
            "The toy group is the additive cyclic group Z/order, not an elliptic-curve group.",
            "The result verifies recoding algebra and bijectivity only; it does not compile gates or estimate a complete oracle.",
            "The published 15,204 CCX saving is reported for Curve25519's full scalar schedule and is not transferred to secp256k1.",
            "A secp256k1 adaptation must be compiled and evaluated with its actual table, lookup, uncompute, and correctness constraints.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int, default=16)
    parser.add_argument("--output", type=Path, default=Path("reports/odd_signed_window_recode.json"))
    args = parser.parse_args()
    report = build_report(args.width)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
