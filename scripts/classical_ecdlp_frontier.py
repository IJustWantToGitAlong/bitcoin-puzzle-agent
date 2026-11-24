"""Reproduce the asymptotic ECDLP crossover arithmetic for secp256k1.

This script does not solve a discrete logarithm, generate candidate scalars,
or perform any key search. It only evaluates published log2(log2(p))
crossover values against the secp256k1 field prime using Decimal precision.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from pathlib import Path
from typing import Any

SECP256K1_P = (1 << 256) - (1 << 32) - 977
FREE_SCHEDULE_THRESHOLD = 43_717_832
PAPER_SCHEDULE_THRESHOLD = 62_914_220


def _log2(value: Decimal) -> Decimal:
    return value.ln() / Decimal(2).ln()


def build_report() -> dict[str, Any]:
    with localcontext() as ctx:
        ctx.prec = 90
        p = Decimal(SECP256K1_P)
        log2_p = _log2(p)
        log2_log2_p = _log2(log2_p)
        free_threshold = Decimal(FREE_SCHEDULE_THRESHOLD)
        paper_threshold = Decimal(PAPER_SCHEDULE_THRESHOLD)
        free_ratio = (free_threshold / log2_log2_p).quantize(
            Decimal("0.000001"), rounding=ROUND_HALF_EVEN
        )
        paper_ratio = (paper_threshold / log2_log2_p).quantize(
            Decimal("0.000001"), rounding=ROUND_HALF_EVEN
        )
        return {
            "schema_version": 1,
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "classification": "literature-based asymptotic crossover arithmetic; not an ECDLP execution",
            "source": {
                "repository": "https://github.com/kaarelkaarelson/fast-ecdlp",
                "version": "v2",
                "paper_date": "2026-11-01",
                "paper_status": "research artifact; IACR ePrint identifier is listed as to appear in the repository README",
            },
            "claimed_algorithm": {
                "method": "Semaev index calculus with fast decomposition/counting",
                "expected_time": "p^(2/m+o(1)) for every fixed m, as claimed in the paper",
                "asymptotically_beats_pollard_rho_for_fixed_m": "m >= 5",
                "important_scope": "public-point elliptic-curve discrete logarithm, not HASH160 preimage search",
            },
            "formalization_status": {
                "decomposition_counting_theorem": "Lean theorem countingRate_all is proved for every m; the challenge statement file contains a sorry placeholder, but Verify.lean type-checks the independent proof against that statement.",
                "index_calculus_reduction": "Lean modules formalize relation-lattice/recovery components with named analytic hypotheses for coverage, group order/factorization, and sparse linear algebra cost.",
                "full_end_to_end_complexity_claim": "paper proof and numerical/toy checks; not one unconditional Lean theorem covering every analytic input",
                "crossover_schedule": "Lean theorems L173.E0Q_arith_free and L173.E0Q_arith_paper check exact schedule arithmetic; they do not prove the engine theorem, free-schedule assumption R1, or base-case lemma",
            },
            "secp256k1": {
                "field_prime_hex": hex(SECP256K1_P),
                "field_prime_decimal": str(SECP256K1_P),
                "log2_p": str(log2_p),
                "log2_log2_p": str(log2_log2_p),
            },
            "published_crossover": {
                "v2_free_schedule_log2_log2_p_threshold_exact": FREE_SCHEDULE_THRESHOLD,
                "v2_free_schedule_threshold_rounded_in_readme": 43_720_000,
                "v2_paper_schedule_log2_log2_p_threshold_exact": PAPER_SCHEDULE_THRESHOLD,
                "v2_paper_schedule_threshold_rounded_in_readme": 62_920_000,
                "free_schedule_threshold_over_secp256k1_metric": str(free_ratio),
                "paper_schedule_threshold_over_secp256k1_metric": str(paper_ratio),
                "free_schedule_equivalent_log2_p_threshold": f"2^{FREE_SCHEDULE_THRESHOLD:,}",
                "paper_schedule_equivalent_log2_p_threshold": f"2^{PAPER_SCHEDULE_THRESHOLD:,}",
                "free_schedule_equivalent_p_threshold": f"2^(2^{FREE_SCHEDULE_THRESHOLD:,})",
                "paper_schedule_equivalent_p_threshold": f"2^(2^{PAPER_SCHEDULE_THRESHOLD:,})",
                "interpretation": "The asymptotic guarantee is millions of times beyond secp256k1 even in the log2(log2(p)) metric; it has no practical impact on 256-bit curves.",
            },
            "puzzle_71_relevance": {
                "target_type": "P2PKH HASH160 address only",
                "public_point_required": True,
                "directly_applicable_to_current_target": False,
                "private_key_search_performed": False,
                "note": "Even if the public point were revealed, the reported crossover is far beyond secp256k1. The algorithm does not invert HASH160 or solve the address-only target.",
            },
            "limitations": [
                "The complexity is asymptotic for fixed m and includes very large hidden constants and a remote crossover.",
                "The main index-calculus theorem relies on analytic inputs and paper proofs; toy experiments do not establish practical performance at 256 bits.",
                "The paper is a research artifact; the repository README says the IACR ePrint identifier is to appear.",
                "No candidate private scalars or keys were generated or searched.",
            ],
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/classical_ecdlp_frontier.json"),
    )
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
