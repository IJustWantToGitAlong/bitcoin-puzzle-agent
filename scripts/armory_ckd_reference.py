"""Reproduce Alan Reiner's 2012 Armory indexed ChildKeyDeriv test vectors.

Reference-only implementation. It derives the published throwaway test tree;
it is not a wallet recovery tool or Puzzle #71 scanner.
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
ROOT_PRIVATE = int("aa" * 32, 16)
ROOT_CHAIN = bytes.fromhex("dd" * 32)

# (path indices, expected private scalar, expected child chain code), copied
# from the original 2012-04-27 etotheipi/ckd_output.txt gist.
PUBLISHED_VECTORS = {
    "M/0": ((0,), "c677f7e86462f30d22eaf35798206c5df65080e9b80378232896a06f24350e7e", "38f8418a58c4519cbc652d41cbaf29a069b52a0e0825474a3b1b70628854c1fb"),
    "M/1": ((1,), "9affe2ba65a020a102ff1685da2b8bbf8d25905c8e256613fe517d8a61df1234", "c6fd4ddd712f3501965c212d7b70ff0e49f1a1c4a5b28e7ae43b40d7e8c31f87"),
    "M/0/0": ((0, 0), "d15f204595f54e2debded3a57e16df2acdd295f31b0ac7d242aaea4ea76a51a9", "c3487013281c251092fddedb6045f3437424803d91584976cf0aac2e60d3f34e"),
    "M/0/1": ((0, 1), "67e7a036d42ba55f1f3371ed2d6684f661189a430f4087a5e48f85c53a4042c7", "b146a80fd1e9c6b65feebe5d06445a160c493158bce1ba591a73524e51a8b7fa"),
    "M/0/0/0": ((0, 0, 0), "505eb7e856d61b8e1c36f25155209f91ab9f8ff928280ca7e886be792799e94b", "fd86b4212e10c2142b3f8b0e77c796742b9d809fc8fdacf7e7b1ac9f27e9c385"),
    "M/0/0/1": ((0, 0, 1), "afb43c36f45131cfa200a5cdf30aac2a9d645ed67bddb76af3093d943ccb88fd", "760ace2164a0dd6b554c2052a6bb2e374c5f620f4c4729838234b3eee88d684b"),
    "M/0/0/2": ((0, 0, 2), "514fd336ef931272d7287dce62741197199ce7f87378eb93d765962c192c8cc4", "18a9577e270124833006d577dc5471e4f4f9a2694cdc16cb3227406085c2faa8"),
    "M/0/1/0": ((0, 1, 0), "ff3d8971a5d8b8eca842b0baea167f97e10ef7dddabc0475d701459fc090dfc3", "39f476bf30270cf9b620056aa8e234672606bca4779b0b23bb76ce5799e73cfd"),
    "M/0/1/1": ((0, 1, 1), "7ec5b59a4b82d1a66b54a3437906a5026b8fee1116b4ff65f2eb9109df093a82", "740895154a15e07cc6161ca291fba3e7bb2fa029b388dd6c2bc5416e8e63b09a"),
    "M/0/1/2": ((0, 1, 2), "5e3add13a3c969af0535a2533cc89f89b163876988109dade440130bd00b1b21", "fd5d67a45e725a97af53814a90933c2eb9d47ef1e77d3ff2e97e9b1e7e9d6f56"),
    "M/1/1": ((1, 1), "b8cb851ff2ff129504c87d5c605b2cad59753ce71bf0cd02aacde8c5aa05bf50", "4ed07788fbd1df7c09b33b0f661320e163aba116b3ac2daf6b3c503293f46e59"),
    "M/1/1/4095": ((1, 1, 4095), "d129376c6a82dfbbcafaef5050699dd0457a90402e8216a344df99b835e97d96", "d2af3fd937b51d1c7f0d418ebc9e37becb475ebe5c25a4a85642ae35ea8836c9"),
    "M/1/1/4294967295": ((1, 1, 0xFFFFFFFF), "7d499b6101bdc3fe80c705f1e1ac9df187e40fa70c6bdefb9dde5436c518cd27", "7ffdc1161f63afe0576a7047edf57b2c0e02173724dcf912ebb5ea1aa026604e"),
}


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
    while scalar:
        if scalar & 1:
            result = point_add(result, addend)
        addend = point_add(addend, addend)
        scalar >>= 1
    return result


def serialize_uncompressed(point: tuple[int, int]) -> bytes:
    x, y = point
    return b"\\x04" + x.to_bytes(32, "big") + y.to_bytes(32, "big")


def serialize_compressed(point: tuple[int, int]) -> bytes:
    x, y = point
    return bytes((2 + (y & 1),)) + x.to_bytes(32, "big")


def child_tweak(parent_public_point: tuple[int, int], chain_code: bytes, index: int) -> tuple[int, bytes]:
    if len(chain_code) != 32:
        raise ValueError("chain code must be exactly 32 bytes")
    if not 0 <= index <= 0xFFFFFFFF:
        raise ValueError("child index must fit uint32")
    message = serialize_uncompressed(parent_public_point) + index.to_bytes(4, "big")
    digest = hmac.new(chain_code, message, hashlib.sha512).digest()
    tweak = int.from_bytes(digest[:32], "big")
    if tweak == 0:
        raise ValueError("zero child multiplier is invalid")
    return tweak, digest[32:]


def derive_private_child(parent_private: int, chain_code: bytes, index: int) -> tuple[int, bytes]:
    if not 1 <= parent_private < CURVE_N:
        raise ValueError("parent private scalar is outside secp256k1 range")
    parent_public = point_multiply(parent_private)
    tweak, child_chain = child_tweak(parent_public, chain_code, index)
    child_private = (tweak * parent_private) % CURVE_N
    if child_private == 0:
        raise ValueError("derived private scalar is zero")
    return child_private, child_chain


def derive_public_child(parent_public: tuple[int, int], chain_code: bytes, index: int) -> tuple[tuple[int, int], bytes]:
    tweak, child_chain = child_tweak(parent_public, chain_code, index)
    child_public = point_multiply(tweak, parent_public)
    if child_public is None:
        raise ValueError("derived public point is infinity")
    return child_public, child_chain


def derive_private_path(path: tuple[int, ...]) -> tuple[int, bytes]:
    private, chain = ROOT_PRIVATE, ROOT_CHAIN
    for index in path:
        private, chain = derive_private_child(private, chain, index)
    return private, chain


def derive_public_path(path: tuple[int, ...]) -> tuple[tuple[int, int], bytes]:
    public, chain = point_multiply(ROOT_PRIVATE), ROOT_CHAIN
    for index in path:
        public, chain = derive_public_child(public, chain, index)
    return public, chain


def verify_published_vectors() -> dict[str, object]:
    verified = []
    for label, (path, expected_private, expected_chain) in PUBLISHED_VECTORS.items():
        private, chain = derive_private_path(path)
        public, public_chain = derive_public_path(path)
        if private.to_bytes(32, "big").hex() != expected_private:
            raise AssertionError(f"{label}: private scalar does not match published gist")
        if chain.hex() != expected_chain:
            raise AssertionError(f"{label}: chain code does not match published gist")
        if public_chain != chain or public != point_multiply(private):
            raise AssertionError(f"{label}: private/public derivations disagree")
        verified.append({
            "path": label,
            "private_scalar": expected_private,
            "chain_code": expected_chain,
            "compressed_public_key": serialize_compressed(public).hex(),
            "private_vector_match": True,
            "public_private_equality": True,
        })
    return {
        "classification": "historical Armory indexed CKD vector reconstruction; reference only",
        "formula": "I=HMAC-SHA512(chain_code, uncompressed_parent_pubkey || BE32(index)); child_scalar=IL*parent_scalar mod n; child_point=IL*parent_point; child_chain=IR",
        "published_paths_verified": len(verified),
        "all_private_scalars_and_chain_codes_match": True,
        "all_private_public_paths_agree": True,
        "puzzle71_candidate_search": False,
        "vectors": verified,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = verify_published_vectors()
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
