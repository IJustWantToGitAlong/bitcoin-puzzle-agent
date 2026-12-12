"""Validate the public address for the BitGo 100 BTC discussion.

This performs Bech32/BIP173 address decoding only. It does not interact with
BitGo systems, infer private keys, recover a witness script, or attempt a spend.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ADDRESS = "bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq"
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
CHARSET_MAP = {char: index for index, char in enumerate(CHARSET)}
GENERATOR = (0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)


def _polymod(values: list[int]) -> int:
    chk = 1
    for value in values:
        top = chk >> 25
        chk = ((chk & 0x1FFFFFF) << 5) ^ value
        for index, generator in enumerate(GENERATOR):
            if (top >> index) & 1:
                chk ^= generator
    return chk


def _hrp_expand(hrp: str) -> list[int]:
    return [ord(char) >> 5 for char in hrp] + [0] + [ord(char) & 31 for char in hrp]


def _convertbits(data: list[int], from_bits: int, to_bits: int) -> bytes:
    accumulator = 0
    bits = 0
    result = bytearray()
    max_value = (1 << to_bits) - 1
    max_accumulator = (1 << (from_bits + to_bits - 1)) - 1
    for value in data:
        if value < 0 or value >> from_bits:
            raise ValueError("Invalid data value in Bech32 payload.")
        accumulator = ((accumulator << from_bits) | value) & max_accumulator
        bits += from_bits
        while bits >= to_bits:
            bits -= to_bits
            result.append((accumulator >> bits) & max_value)
    if bits >= from_bits or ((accumulator << (to_bits - bits)) & max_value):
        raise ValueError("Invalid or non-zero Bech32 padding.")
    return bytes(result)


def decode_segwit_address(address: str) -> dict:
    if not isinstance(address, str) or not address:
        raise ValueError("Address must be a non-empty string.")
    if len(address) > 90:
        raise ValueError("Bech32 address exceeds 90 characters.")
    if address.lower() != address and address.upper() != address:
        raise ValueError("Mixed-case Bech32 address is invalid.")
    normalized = address.lower()
    separator = normalized.rfind("1")
    if separator < 1 or separator + 7 > len(normalized):
        raise ValueError("Invalid Bech32 separator or payload length.")
    hrp = normalized[:separator]
    try:
        data = [CHARSET_MAP[char] for char in normalized[separator + 1:]]
    except KeyError as exc:
        raise ValueError(f"Invalid Bech32 character: {exc.args[0]!r}") from exc
    if _polymod(_hrp_expand(hrp) + data) != 1:
        raise ValueError("Bech32 checksum mismatch.")
    payload = data[:-6]
    if not payload:
        raise ValueError("Missing witness version.")
    witness_version = payload[0]
    if witness_version > 16:
        raise ValueError("Witness version must be between 0 and 16.")
    program = _convertbits(payload[1:], 5, 8)
    if not 2 <= len(program) <= 40:
        raise ValueError("Witness program must be between 2 and 40 bytes.")
    if witness_version == 0 and len(program) not in (20, 32):
        raise ValueError("Witness v0 program must be 20 or 32 bytes.")
    if hrp != "bc":
        raise ValueError(f"Expected Bitcoin mainnet HRP 'bc', got {hrp!r}.")
    if witness_version == 0 and len(program) == 32:
        address_type = "P2WSH (SegWit v0, 32-byte witness program)"
    elif witness_version == 0 and len(program) == 20:
        address_type = "P2WPKH (SegWit v0, 20-byte witness program)"
    else:
        address_type = f"SegWit v{witness_version} (witness program {len(program)} bytes)"
    script_pubkey = bytes([witness_version if witness_version else 0, len(program)]) + program
    return {
        "address": normalized,
        "network": "bitcoin-mainnet",
        "hrp": hrp,
        "witness_version": witness_version,
        "witness_program_hex": program.hex(),
        "witness_program_bytes": len(program),
        "address_type": address_type,
        "script_pubkey_hex": script_pubkey.hex(),
        "checksum_valid": True,
        "interpretation": (
            "The address commits to a 32-byte witness script hash. The address alone "
            "does not reveal the witness script, signing threshold, key holders, or "
            "whether the output is spendable under any assumed challenge rules."
            if witness_version == 0 and len(program) == 32
            else "Address encoding decoded; this report does not assess wallet control or spendability."
        ),
    }


def build_report() -> dict:
    decoded = decode_segwit_address(ADDRESS)
    if decoded["witness_version"] != 0 or decoded["witness_program_bytes"] != 32:
        raise AssertionError("Published target is not the expected v0 32-byte witness program.")
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source": "public address string linked in the Reddit challenge discussion",
        **decoded,
        "scope": [
            "Public address encoding and scriptPubKey derivation only.",
            "No connection to BitGo systems or any other private system.",
            "No private-key search, witness-script guessing, credential access, or transaction construction.",
            "The actual witness script is not derivable from the address; it is only revealed by a valid spend witness.",
            "A P2WSH output is not proof of a particular multisig policy; that requires the witness script or authoritative wallet documentation.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/bitgo_100btc_address.json"))
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
