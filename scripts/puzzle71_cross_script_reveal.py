"""Check public-key disclosure through script families sharing Puzzle #71 HASH160.

The monitor checks P2PKH, native P2WPKH, and nested P2SH-P2WPKH addresses.
It cannot establish global non-disclosure (for example, a bare P2PK output or
external publication), and it never derives or searches a private key.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen

HASH160_HEX = "f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8"
P2PKH_ADDRESS = "1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU"
P2WPKH_ADDRESS = "bc1q7m65x8f9h0mmzt52mkd0tc68t3z2pfdcxqn7de"
P2SH_P2WPKH_ADDRESS = "36rRUPzhHyrkyNq9PD2B8WpTikki459JRn"
SATOSHIS_PER_BTC = 100_000_000
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
BASE58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _hash160(data: bytes) -> bytes:
    return hashlib.new("ripemd160", hashlib.sha256(data).digest()).digest()


def _base58check(version: int, payload: bytes) -> str:
    body = bytes([version]) + payload
    raw = body + hashlib.sha256(hashlib.sha256(body).digest()).digest()[:4]
    value = int.from_bytes(raw, "big")
    encoded = ""
    while value:
        value, rem = divmod(value, 58)
        encoded = BASE58[rem] + encoded
    leading = len(raw) - len(raw.lstrip(b"\0"))
    return "1" * leading + (encoded or "1")


def _convertbits(data: bytes, frombits: int = 8, tobits: int = 5) -> list[int]:
    acc = 0
    bits = 0
    result: list[int] = []
    for value in data:
        acc = (acc << frombits) | value
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            result.append((acc >> bits) & ((1 << tobits) - 1))
    if bits:
        result.append((acc << (tobits - bits)) & ((1 << tobits) - 1))
    return result


def _bech32_polymod(values: list[int]) -> int:
    generators = (0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)
    check = 1
    for value in values:
        top = check >> 25
        check = ((check & 0x1FFFFFF) << 5) ^ value
        for i, generator in enumerate(generators):
            if (top >> i) & 1:
                check ^= generator
    return check


def _bech32_encode(hrp: str, data: list[int]) -> str:
    expanded = [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]
    polymod = _bech32_polymod(expanded + data + [0] * 6) ^ 1
    checksum = [(polymod >> (5 * (5 - i))) & 31 for i in range(6)]
    return hrp + "1" + "".join(CHARSET[x] for x in data + checksum)


def derive_related_addresses(hash160_hex: str = HASH160_HEX) -> dict[str, str]:
    digest = bytes.fromhex(hash160_hex)
    if len(digest) != 20:
        raise ValueError("HASH160 must be exactly 20 bytes")
    p2pkh = _base58check(0x00, digest)
    p2wpkh = _bech32_encode("bc", [0] + _convertbits(digest))
    redeem_script = b"\x00\x14" + digest
    p2sh_p2wpkh = _base58check(0x05, _hash160(redeem_script))
    return {"p2pkh": p2pkh, "p2wpkh": p2wpkh, "p2sh_p2wpkh": p2sh_p2wpkh}


ADDRESSES = derive_related_addresses()
EXPECTED = {
    "p2pkh": P2PKH_ADDRESS,
    "p2wpkh": P2WPKH_ADDRESS,
    "p2sh_p2wpkh": P2SH_P2WPKH_ADDRESS,
}
if ADDRESSES != EXPECTED:
    raise RuntimeError("Derived script-family addresses do not match the checked constants")


def _stats(payload: dict[str, Any], address: str, section: str, enforce_spent_limits: bool = True) -> dict[str, int]:
    if payload.get("address") != address:
        raise ValueError(f"{section}: explorer response address mismatch")
    stats = payload.get(section)
    if not isinstance(stats, dict):
        raise ValueError(f"{section}: missing stats object")
    result: dict[str, int] = {}
    for key in ("funded_txo_count", "funded_txo_sum", "spent_txo_count", "spent_txo_sum", "tx_count"):
        value = stats.get(key)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{section}.{key} must be a nonnegative integer")
        result[key] = value
    # Confirmed spent totals cannot exceed confirmed funded totals. Mempool
    # spends can consume confirmed UTXOs, so they need not be <= mempool funds.
    if enforce_spent_limits and result["spent_txo_count"] > result["funded_txo_count"]:
        raise ValueError(f"{section}: spent output count exceeds funded count")
    if enforce_spent_limits and result["spent_txo_sum"] > result["funded_txo_sum"]:
        raise ValueError(f"{section}: spent value exceeds funded value")
    return result


def summarize_address(payload: dict[str, Any], script_id: str) -> dict[str, Any]:
    address = EXPECTED[script_id]
    chain = _stats(payload, address, "chain_stats")
    mempool = _stats(payload, address, "mempool_stats", enforce_spent_limits=False)
    confirmed_spend = chain["spent_txo_count"] > 0
    pending_spend = mempool["spent_txo_count"] > 0
    confirmed_balance = chain["funded_txo_sum"] - chain["spent_txo_sum"]
    return {
        "script_id": script_id,
        "address": address,
        "script_type": {"p2pkh": "P2PKH", "p2wpkh": "P2WPKH", "p2sh_p2wpkh": "P2SH-P2WPKH"}[script_id],
        "chain_stats": chain,
        "mempool_stats": mempool,
        "confirmed_balance_sats": confirmed_balance,
        "confirmed_balance_btc": f"{confirmed_balance / SATOSHIS_PER_BTC:.8f}",
        "confirmed_spend": confirmed_spend,
        "pending_spend": pending_spend,
        "spend_reveals_same_public_key": confirmed_spend or pending_spend,
        "state": "revealed_by_confirmed_spend" if confirmed_spend else "revealed_by_pending_spend" if pending_spend else "no_spend_seen",
    }


def build_report(payloads: dict[str, dict[str, Any] | Exception], checked_at: str | None = None) -> dict[str, Any]:
    results: dict[str, Any] = {}
    for script_id, address in EXPECTED.items():
        payload = payloads.get(script_id)
        if isinstance(payload, Exception) or payload is None:
            results[script_id] = {
                "script_id": script_id,
                "address": address,
                "state": "unknown",
                "error": f"{type(payload).__name__}: {payload}" if isinstance(payload, Exception) else "No explorer response",
                "spend_reveals_same_public_key": None,
            }
        else:
            try:
                results[script_id] = summarize_address(payload, script_id)
            except (TypeError, ValueError) as exc:
                results[script_id] = {
                    "script_id": script_id,
                    "address": address,
                    "state": "invalid_response",
                    "error": f"{type(exc).__name__}: {exc}",
                    "spend_reveals_same_public_key": None,
                }

    any_revealed = any(row.get("spend_reveals_same_public_key") is True for row in results.values())
    all_checked = all(row.get("spend_reveals_same_public_key") is not None for row in results.values())
    if any_revealed:
        reveal_state = "revealed_by_checked_script_family_spend"
        reveal_value: bool | None = True
    elif all_checked:
        reveal_state = "no_spend_seen_in_checked_script_families"
        reveal_value = False
    else:
        reveal_state = "unknown_incomplete_script_family_data"
        reveal_value = None

    return {
        "schema_version": 1,
        "checked_utc": checked_at or datetime.now(timezone.utc).isoformat(),
        "status": "ok" if all_checked else "partial",
        "source": "mempool.space public address API",
        "source_base_url": "https://mempool.space/api/address/",
        "hash160": HASH160_HEX,
        "derived_addresses": EXPECTED,
        "checked_script_families": ["P2PKH", "P2WPKH", "P2SH-P2WPKH"],
        "per_address": results,
        "same_public_key_revealed_by_checked_script_families": reveal_value,
        "script_family_reveal_state": reveal_state,
        "global_public_key_known": None,
        "global_public_key_status": "not_exhaustive; bare P2PK outputs, other scripts, and external disclosures are not checked",
        "limitations": [
            "A spend from any checked script family reveals the public key associated with this HASH160 in scriptSig or witness data.",
            "No spend in these three address forms does not prove the public key is unknown globally.",
            "Explorer data is third-party and may lag or be unavailable; incomplete data yields unknown, not false.",
        ],
        "private_key_search_performed": False,
        "transaction_constructed_or_signed": False,
    }


def fetch_payload(address: str, timeout: int = 15) -> dict[str, Any]:
    url = f"https://mempool.space/api/address/{address}"
    request = Request(url, headers={"User-Agent": "bitcoin-puzzle-agent/1.0 (public metadata monitor)"})
    with urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Explorer response must be a JSON object")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/puzzle71_cross_script_reveal.json"))
    parser.add_argument("--timeout", type=int, default=15)
    parser.add_argument("--allow-unavailable", action="store_true")
    args = parser.parse_args()
    payloads: dict[str, dict[str, Any] | Exception] = {}
    for script_id, address in EXPECTED.items():
        try:
            payloads[script_id] = fetch_payload(address, args.timeout)
        except (URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError) as exc:
            payloads[script_id] = exc
    report = build_report(payloads)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "ok" or args.allow_unavailable else 1


if __name__ == "__main__":
    raise SystemExit(main())
