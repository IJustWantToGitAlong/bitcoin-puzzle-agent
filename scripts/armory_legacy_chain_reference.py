"""Reference implementation of the released legacy Armory sequential key chain.

This is a source-based reproduction of Armory's documented previous-key
algorithm. It is not BIP32, not a Puzzle #71 solver, and performs no scan.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
from pathlib import Path

FIELD_P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
CURVE_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
GENERATOR = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)
CHAINCODE_LABEL = b"Derive Chaincode from Root Key"


def hash256(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def derive_chain_code(root_private_bytes: bytes) -> bytes:
    if len(root_private_bytes) != 32:
        raise ValueError("root private key must be exactly 32 bytes")
    return hmac.new(
        hash256(root_private_bytes),
        CHAINCODE_LABEL,
        hashlib.sha256,
    ).digest()


def point_add(left: tuple[int, int] | None, right: tuple[int, int] | None) -> tuple[int, int] | None:
    if left is None:
        return right
    if right is None:
        return left
    x1, y1 = left
    x2, y2 = right
    if x1 == x2 and (y1 + y2) % FIELD_P == 0:
        return None
    if left == right:
        slope = (3 * x1 * x1) * pow(2 * y1, -1, FIELD_P) % FIELD_P
    else:
        slope = (y2 - y1) * pow((x2 - x1) % FIELD_P, -1, FIELD_P) % FIELD_P
    x3 = (slope * slope - x1 - x2) % FIELD_P
    return x3, (slope * (x1 - x3) - y1) % FIELD_P


def point_multiply(scalar: int, point: tuple[int, int] | None = GENERATOR) -> tuple[int, int] | None:
    result = None
    addend = point
    scalar %= CURVE_N
    while scalar:
        if scalar & 1:
            result = point_add(result, addend)
        addend = point_add(addend, addend)
        scalar >>= 1
    return result


def serialize_uncompressed(point: tuple[int, int]) -> bytes:
    x, y = point
    return bytes([4]) + x.to_bytes(32, "big") + y.to_bytes(32, "big")


def serialize_compressed(point: tuple[int, int]) -> bytes:
    x, y = point
    return bytes([2 + (y & 1)]) + x.to_bytes(32, "big")


def chain_multiplier(chain_code: bytes, parent_public: tuple[int, int]) -> int:
    if len(chain_code) != 32:
        raise ValueError("chain code must be exactly 32 bytes")
    public_hash = hash256(serialize_uncompressed(parent_public))
    mixed = bytes(a ^ b for a, b in zip(chain_code, public_hash))
    return int.from_bytes(mixed, "big")


def derive_private_next(parent_private: int, chain_code: bytes) -> int:
    if not 1 <= parent_private < CURVE_N:
        raise ValueError("parent private scalar is outside secp256k1 range")
    parent_public = point_multiply(parent_private)
    multiplier = chain_multiplier(chain_code, parent_public)
    child_private = (multiplier * parent_private) % CURVE_N
    if child_private == 0:
        raise ValueError("derived private scalar is zero")
    return child_private


def derive_public_next(parent_public: tuple[int, int], chain_code: bytes) -> tuple[int, int]:
    multiplier = chain_multiplier(chain_code, parent_public)
    child_public = point_multiply(multiplier, parent_public)
    if child_public is None:
        raise ValueError("derived public point is infinity")
    return child_public


def derive_private_sequence(root_private: int, chain_code: bytes, child_count: int) -> list[int]:
    if child_count < 0:
        raise ValueError("child_count must be nonnegative")
    sequence = [root_private]
    for _ in range(child_count):
        sequence.append(derive_private_next(sequence[-1], chain_code))
    return sequence


def derive_public_sequence(root_public: tuple[int, int], chain_code: bytes, child_count: int) -> list[tuple[int, int]]:
    if child_count < 0:
        raise ValueError("child_count must be nonnegative")
    sequence = [root_public]
    for _ in range(child_count):
        sequence.append(derive_public_next(sequence[-1], chain_code))
    return sequence


def verify_reference_vectors() -> dict[str, object]:
    root_private = 1
    root_bytes = root_private.to_bytes(32, "big")
    chain_code = derive_chain_code(root_bytes)
    private_sequence = derive_private_sequence(root_private, chain_code, 3)
    public_sequence = derive_public_sequence(point_multiply(root_private), chain_code, 3)
    expected_private = [
        "0000000000000000000000000000000000000000000000000000000000000001",
        "f6a6c37001ed6c5801742568526160cd7970e652db2dbac8a61833a36e5816bb",
        "89ba4cea0747aea0413539550cf7a135ccee72145de9c87f3dc6b13e56b01204",
        "ab87b5583b01c6618704eb881f83d8fbc6debc235fc8eb85430806f3c4e5a333",
    ]
    if [value.to_bytes(32, "big").hex() for value in private_sequence] != expected_private:
        raise AssertionError("legacy Armory private sequence known-answer mismatch")
    for private, public in zip(private_sequence, public_sequence):
        if point_multiply(private) != public:
            raise AssertionError("legacy Armory private/public sequence mismatch")
    return {
        "classification": "legacy Armory sequential previous-key chain; reference only",
        "root_chain_code": chain_code.hex(),
        "child_count": 3,
        "private_public_sequence_matches": True,
        "puzzle71_candidate_search": False,
        "sequence": [
            {
                "sequence_position": index,
                "private_scalar": private.to_bytes(32, "big").hex(),
                "compressed_public_key": serialize_compressed(public).hex(),
                "uncompressed_public_key": serialize_uncompressed(public).hex(),
            }
            for index, (private, public) in enumerate(zip(private_sequence, public_sequence))
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = verify_reference_vectors()
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
