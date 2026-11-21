"""Reproducible feasibility analysis for the public Bitcoin Puzzle #71.

This module validates the published P2PKH address and interval arithmetic. It
does not derive, store, or scan candidate private keys and never signs spends.
"""
import hashlib
from fractions import Fraction
import json
from datetime import datetime, timezone
from pathlib import Path

TARGET_ID = 71
ADDRESS = "1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU"
EXPECTED_HASH160 = "f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8"
START = 0x400000000000000000
END = 0x7fffffffffffffffff
NOMINAL_REWARD_BTC = 7.1
ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def base58_decode(text):
    value = 0
    for char in text:
        if char not in ALPHABET:
            raise ValueError(f"Invalid Base58 character: {char!r}")
        value = value * 58 + ALPHABET.index(char)
    body = value.to_bytes((value.bit_length() + 7) // 8, "big") if value else b""
    leading_zeroes = len(text) - len(text.lstrip("1"))
    return b"\x00" * leading_zeroes + body


def decode_p2pkh(address):
    decoded = base58_decode(address)
    if len(decoded) != 25:
        raise ValueError(f"Expected 25 decoded bytes, got {len(decoded)}.")
    payload, checksum = decoded[:-4], decoded[-4:]
    expected = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    if checksum != expected:
        raise ValueError("Base58Check checksum mismatch.")
    version = payload[0]
    if version != 0x00:
        raise ValueError(f"Expected mainnet P2PKH version 0x00, got {version:#x}.")
    return payload[1:].hex()


def build_report():
    decoded_hash160 = decode_p2pkh(ADDRESS)
    count = END - START + 1
    if count != 1 << 70 or START != 1 << 70 or END != (1 << 71) - 1:
        raise AssertionError("Puzzle #71 interval constants failed exact arithmetic.")
    if decoded_hash160 != EXPECTED_HASH160:
        raise AssertionError("Address HASH160 does not match the independently published target.")
    expected_checks = Fraction(count + 1, 2)
    if expected_checks.denominator == 1:
        expected_checks_exact = str(expected_checks.numerator)
    elif expected_checks.denominator == 2:
        expected_checks_exact = f"{expected_checks.numerator // 2}.5"
    else:
        expected_checks_exact = f"{expected_checks.numerator}/{expected_checks.denominator}"
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "puzzle_id": TARGET_ID,
        "address": ADDRESS,
        "address_type": "mainnet P2PKH",
        "base58check_valid": True,
        "hash160": decoded_hash160,
        "published_hash160_matches": decoded_hash160 == EXPECTED_HASH160,
        "range_start_hex": hex(START),
        "range_end_hex": hex(END),
        "range_start_decimal": str(START),
        "range_end_decimal": str(END),
        "candidate_count_exact": str(count),
        "search_bits": 70,
        "expected_hash160_checks_under_uniform_key_assumption": expected_checks_exact,
        "expected_hash160_checks_formula": "(N+1)/2",
        "nominal_catalog_reward_btc": NOMINAL_REWARD_BTC,
        "search_class": "address-only",
        "method_assessment": {
            "classical": "Candidate scalar -> secp256k1 public key -> compressed-key HASH160 -> compare. Exact expected checks under a uniform-key assumption are (N+1)/2 = 2^69 + 0.5, approximately 2^69.",
            "kangaroo_bsgs": "Not directly applicable while only HASH160/address is known; these bounded discrete-log methods require the actual public curve point.",
            "quantum_grover": "Theoretical quadratic query reduction for an unstructured address-preimage search, but each oracle call requires a large reversible secp256k1-plus-HASH160 circuit and fault-tolerant resources.",
            "quantum_shor": "Would address the elliptic-curve discrete logarithm if the public key became available, but practical execution requires a large fault-tolerant quantum computer. The current two-qubit IBM experiments are not cryptanalytic capability.",
        },
        "safety_and_scope": [
            "This report validates public challenge metadata only.",
            "No candidate private keys are generated or searched.",
            "No private key material is stored.",
            "No transaction is constructed or signed.",
            "Nominal catalog reward is not asserted to equal current spendable on-chain balance."
        ]
    }


def render_markdown(report):
    lines = [
        "# Bitcoin Puzzle #71: reproducible feasibility note",
        "",
        f"Generated (UTC): {report['generated_utc']}",
        f"- Address: `{ADDRESS}` (Base58Check valid mainnet P2PKH)",
        f"- HASH160: `{report['hash160']}`",
        f"- Inclusive interval: `{report['range_start_hex']}` to `{report['range_end_hex']}`",
        f"- Exact candidate count: `{report['candidate_count_exact']} = 2^70`",
        f"- Expected candidate checks under uniformity: `{report['expected_hash160_checks_under_uniform_key_assumption']}` (exact; approximately `2^69`)", 
        f"- Nominal catalog reward: {NOMINAL_REWARD_BTC:.1f} BTC (not a live-balance assertion)",
        "",
        "## Which algorithms fit?",
        "",
        "**Address-only classical search:** derive each candidate public key, compress it, compute HASH160, and compare. The expected work is about half the interval if the hidden key is uniformly distributed.",
        "",
        "**Kangaroo / BSGS:** not directly usable from HASH160 alone. They solve a bounded discrete logarithm when the public curve point is known. A P2PKH spend can reveal the public key, but no such point is supplied by this puzzle's address-only record.",
        "",
        "**Quantum:** Grover offers a theoretical quadratic query reduction for generic preimage search, but the reversible secp256k1 and HASH160 oracle is enormous. Shor applies to the discrete-log problem if a public key is available, but needs a large fault-tolerant quantum computer. The project's two-qubit IBM experiments do not make either route practical.",
        "",
        "## Research discipline",
        "",
        "- This is a public-metadata and feasibility report, not a claim that a key has been found.",
        "- No private keys are generated or searched; no wallet is accessed; no transaction is signed.",
        "- The catalog's nominal prize is not assumed to be the live spendable balance.",
        ""
    ]
    return "\n".join(lines)


def main():
    report = build_report()
    Path("reports").mkdir(exist_ok=True)
    Path("reports/puzzle71_analysis.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    Path("reports/puzzle71_analysis.md").write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
