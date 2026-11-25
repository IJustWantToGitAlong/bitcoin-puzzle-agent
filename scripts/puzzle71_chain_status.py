"""Monitor whether Puzzle #71's P2PKH public key has been revealed on-chain.

Reads only public address statistics from mempool.space. It never constructs
transactions, derives keys, or searches candidate scalars.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen

ADDRESS = "1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU"
API_URL = f"https://mempool.space/api/address/{ADDRESS}"
SATOSHIS_PER_BTC = 100_000_000


def _nonnegative_int(obj: dict[str, Any], key: str, section: str) -> int:
    value = obj.get(key)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{section}.{key} must be a nonnegative integer")
    return value


def build_report(payload: dict[str, Any], checked_at: str | None = None) -> dict[str, Any]:
    if payload.get("address") != ADDRESS:
        raise ValueError("Explorer response address does not match Puzzle #71")
    chain = payload.get("chain_stats")
    mempool = payload.get("mempool_stats")
    if not isinstance(chain, dict) or not isinstance(mempool, dict):
        raise ValueError("Explorer response is missing chain_stats or mempool_stats")

    fields = ("funded_txo_count", "funded_txo_sum", "spent_txo_count", "spent_txo_sum", "tx_count")
    c = {key: _nonnegative_int(chain, key, "chain_stats") for key in fields}
    m = {key: _nonnegative_int(mempool, key, "mempool_stats") for key in fields}
    if c["spent_txo_count"] > c["funded_txo_count"]:
        raise ValueError("Confirmed spent output count exceeds funded output count")
    if c["spent_txo_sum"] > c["funded_txo_sum"]:
        raise ValueError("Confirmed spent value exceeds funded value")

    confirmed_balance = c["funded_txo_sum"] - c["spent_txo_sum"]
    mempool_balance_delta = m["funded_txo_sum"] - m["spent_txo_sum"]
    confirmed_spend = c["spent_txo_count"] > 0
    pending_spend = m["spent_txo_count"] > 0
    revealed = confirmed_spend or pending_spend
    if confirmed_spend:
        state = "revealed_by_confirmed_spend"
    elif pending_spend:
        state = "revealed_by_pending_spend"
    else:
        state = "not_yet_revealed"

    return {
        "schema_version": 1,
        "checked_utc": checked_at or datetime.now(timezone.utc).isoformat(),
        "status": "ok",
        "source": "mempool.space public address API",
        "source_url": API_URL,
        "address": ADDRESS,
        "address_type": "mainnet P2PKH",
        "chain_stats": c,
        "mempool_stats": m,
        "confirmed_balance_sats": confirmed_balance,
        "confirmed_balance_btc": f"{confirmed_balance / SATOSHIS_PER_BTC:.8f}",
        "mempool_balance_delta_sats": mempool_balance_delta,
        "address_spend_reveals_public_key": revealed,
        "address_spend_reveal_state": state if revealed else "no_spend_seen",
        "global_public_key_known": None,
        "global_public_key_status": "not_assessed",
        "interpretation": (
            "A spend from a legacy P2PKH output reveals its public key in the input scriptSig."
            if revealed else
            "No confirmed or pending spend from this P2PKH address is reported; this does not rule out disclosure through another address/script or an external source."
        ),
        "limitations": [
            "Explorer statistics are third-party data and may be delayed or unavailable.",
            "This monitor detects whether an output to the address has been spent; it does not inspect private keys or search the puzzle interval.",
            "A status of not_yet_revealed is only as current as the explorer response timestamp.",
        ],
        "private_key_search_performed": False,
        "transaction_constructed_or_signed": False,
    }


def unavailable_report(error: Exception, checked_at: str | None = None) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "checked_utc": checked_at or datetime.now(timezone.utc).isoformat(),
        "status": "unavailable",
        "source": "mempool.space public address API",
        "source_url": API_URL,
        "address": ADDRESS,
        "address_spend_reveals_public_key": None,
        "address_spend_reveal_state": "unknown",
        "global_public_key_known": None,
        "global_public_key_status": "not_assessed",
        "error": f"{type(error).__name__}: {error}",
        "limitations": ["No on-chain conclusion can be drawn when the explorer is unavailable."],
        "private_key_search_performed": False,
        "transaction_constructed_or_signed": False,
    }


def fetch_payload(timeout: int = 15) -> dict[str, Any]:
    request = Request(API_URL, headers={"User-Agent": "bitcoin-puzzle-agent/1.0 (public metadata monitor)"})
    with urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Explorer response must be a JSON object")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/puzzle71_chain_status.json"))
    parser.add_argument("--timeout", type=int, default=15)
    parser.add_argument("--allow-unavailable", action="store_true", help="write an unknown status and exit successfully if the API is unavailable")
    args = parser.parse_args()
    try:
        report = build_report(fetch_payload(args.timeout))
    except (URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError) as exc:
        report = unavailable_report(exc)
        exit_code = 0 if args.allow_unavailable else 1
    else:
        exit_code = 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
