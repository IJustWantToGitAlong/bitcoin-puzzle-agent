"""CPU known-answer reference for secp256k1 public-key derivation + HASH160.

This is a correctness oracle for future GPU scalar-multiplication work. It
uses fixed public test scalars only; it is not a private-key scanner, puzzle
search, or performance benchmark.
"""
import hashlib

from secp256k1_fixed_vector_benchmark import G, N, on_curve, scalar_mult


# Fixed regression vectors: scalar -> compressed SEC1 public key -> HASH160.
# Scalar 1 is the standard Bitcoin generator-key HASH160 test vector.
VECTORS = [
    (
        1,
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798",
        "751e76e8199196d454941c45d1b3a323f1433bd6",
    ),
    (
        2,
        "02c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5",
        "06afd46bcdfd22ef94ac122aa11f241244a37ecc",
    ),
    (
        3,
        "02f9308a019258c31049344f85f89d5229b531c845836f99b08601f113bce036f9",
        "7dd65592d0ab2fe0d0257d571abf032cd9db93dc",
    ),
    (
        5,
        "022f8bde4d1a07209355b4a7250a5c5128e88b84bddc619ab7cba8d569b240efe4",
        "4747e8746cddb33b0f7f95a90f89f89fb387cbb6",
    ),
    (
        7,
        "025cbdf0646e5db4eaa398f365f2ea7a0e3d419b7e0330e39ce92bddedcac4f9bc",
        "5dedfbf9ea599dd4e3ca6a80b333c472fd0b3f69",
    ),
    (
        16,
        "03e60fce93b59e9ec53011aabc21c23e97b2a31369b87a5ae9c44ee89e2a6dec0a",
        "60aa32549d990a09863b8fd4ce611ebd70bb310b",
    ),
    (
        0x123456789ABCDEF,
        "031a1fd15fce078234aa292fc024178056bf006433c9b4bd208f59eb4c9efec95b",
        "4397adfab8b6ff9072509e8eeb5f34bda819a2ad",
    ),
    (
        0xDEADBEEF,
        "0276d2fdf1302d1fa9556f4df94ec84cefba6d482e54f47c6c2a238c1baa560f0e",
        "3cb82382e846d6bbdbbf118f6e2119d84b0662fe",
    ),
]


def compressed_public_key(point):
    if point is None or not on_curve(point):
        raise ValueError("expected a finite secp256k1 point")
    x, y = point
    return bytes((2 | (y & 1),)) + x.to_bytes(32, "big")


def hash160(data):
    return hashlib.new("ripemd160", hashlib.sha256(data).digest()).digest()


def main():
    if G is None or not on_curve(G):
        raise SystemExit("FAIL: reference generator is not on secp256k1")

    for scalar, expected_pub_hex, expected_hash_hex in VECTORS:
        if not 1 <= scalar < N:
            raise SystemExit(f"FAIL: invalid fixed test scalar {scalar}")
        point = scalar_mult(scalar, G)
        actual_pub = compressed_public_key(point).hex()
        actual_hash = hash160(bytes.fromhex(actual_pub)).hex()
        if actual_pub != expected_pub_hex or actual_hash != expected_hash_hex:
            raise SystemExit(
                f"FAIL scalar={scalar}: pubkey={actual_pub}, HASH160={actual_hash}"
            )
        print(f"scalar {scalar:#x}: PASS")
        print(f"  compressed pubkey: {actual_pub}")
        print(f"  HASH160: {actual_hash}")

    # Scalar zero is the group identity (point at infinity), not an invalid
    # group scalar. It cannot be serialized as a compressed SEC1 public key.
    if scalar_mult(0, G) is not None:
        raise SystemExit("FAIL: scalar zero did not produce point at infinity")

    for invalid in (-1, N):
        try:
            scalar_mult(invalid, G)
        except ValueError:
            continue
        raise SystemExit(f"FAIL: out-of-range scalar {invalid} was accepted")

    print(f"PASS: {len(VECTORS)} secp256k1 -> compressed-pubkey -> HASH160 vectors")
    print("PASS: scalar-zero identity and out-of-range scalar rejection")
    print("Scope: CPU reference only; no GPU scalar multiplication or puzzle search.")


if __name__ == "__main__":
    main()
