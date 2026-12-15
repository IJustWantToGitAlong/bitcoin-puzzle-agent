"""Real bounded Bitcoin P2PKH candidate scanner for Puzzle #71.

Uses libsecp256k1 through coincurve. This is a genuine scalar -> public-key ->
HASH160 check, unlike the repository's fixed-vector repetition benchmarks.
Only explicitly bounded intervals are scanned; no unbounded job is started.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone

TARGET_HASH160 = "f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8"
PUZZLE_START = 1 << 70
PUZZLE_END = (1 << 71) - 1
SECP256K1_ORDER = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141


def hash160(data: bytes) -> bytes:
    sha = hashlib.sha256(data).digest()
    return hashlib.new("ripemd160", sha).digest()


def derive_hashes(secret: int) -> dict[str, str]:
    """Return compressed and uncompressed public-key HASH160 values."""
    if not 1 <= secret < SECP256K1_ORDER:
        raise ValueError("candidate scalar is outside the valid secp256k1 range")
    try:
        from coincurve import PrivateKey
    except ImportError as exc:
        raise RuntimeError("Install the audited libsecp256k1 binding: python -m pip install coincurve") from exc
    public_key = PrivateKey.from_int(secret).public_key
    return {
        "compressed": hash160(public_key.format(compressed=True)).hex(),
        "uncompressed": hash160(public_key.format(compressed=False)).hex(),
    }


@dataclass
class SearchReport:
    target_hash160: str
    start_hex: str
    end_hex: str
    candidates_checked: int
    elapsed_seconds: float
    candidates_per_second: float
    compression_modes_checked: list[str]
    match_found: bool
    matched_scalar_hex: str | None
    generated_utc: str
    scope: str = "real secp256k1 public-key derivation plus HASH160 comparison"


def scan(start: int, count: int, target: str = TARGET_HASH160,
         modes: tuple[str, ...] = ("compressed", "uncompressed")) -> SearchReport:
    if not (PUZZLE_START <= start <= PUZZLE_END):
        raise ValueError("start must be inside the exact Puzzle #71 interval")
    if count < 1 or start + count - 1 > PUZZLE_END:
        raise ValueError("count must be positive and the inclusive shard must stay inside Puzzle #71")
    if len(target) != 40 or any(c not in "0123456789abcdefABCDEF" for c in target):
        raise ValueError("target must be exactly 20 bytes of hexadecimal HASH160")
    if not modes or any(m not in ("compressed", "uncompressed") for m in modes):
        raise ValueError("modes must contain compressed and/or uncompressed")
    target = target.lower()
    t0 = time.perf_counter()
    match = None
    checked = 0
    for secret in range(start, start + count):
        hashes = derive_hashes(secret)
        checked += 1
        if any(hashes[m] == target for m in modes):
            match = secret
            break
    elapsed = max(time.perf_counter() - t0, 1e-12)
    return SearchReport(
        target_hash160=target, start_hex=hex(start),
        end_hex=hex(start + checked - 1), candidates_checked=checked,
        elapsed_seconds=elapsed, candidates_per_second=checked / elapsed,
        compression_modes_checked=list(modes), match_found=match is not None,
        matched_scalar_hex=hex(match) if match is not None else None,
        generated_utc=datetime.now(timezone.utc).isoformat(),
    )


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", required=True, type=lambda x: int(x, 0),
                   help="first scalar (decimal or 0x-prefixed hex)")
    p.add_argument("--count", required=True, type=int,
                   help="number of consecutive candidates; bounded shard only")
    p.add_argument("--target", default=TARGET_HASH160)
    p.add_argument("--mode", choices=("both", "compressed", "uncompressed"), default="both")
    p.add_argument("--output", help="optional JSON report path")
    args = p.parse_args()
    modes = ("compressed", "uncompressed") if args.mode == "both" else (args.mode,)
    report = asdict(scan(args.start, args.count, args.target, modes))
    rendered = json.dumps(report, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(rendered + "\n")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
