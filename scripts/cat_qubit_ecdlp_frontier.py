"""Reproduce the cat-qubit secp256k1 ECDLP resource and bit-flip accounting.

Paper-data arithmetic only. This is not a QPU execution, a Shor circuit
implementation, or a Puzzle #71 HASH160 oracle.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SECONDS_PER_YEAR = 365.25 * 24 * 60 * 60
ERROR_CORRECTION_CYCLE_SECONDS = 1e-6
DECODER_REACTION_SECONDS = 10e-6
PHASE_FLIP_PROBABILITY = 5e-4

ECDLP = {
    "logical_qubits": 1462,
    "toffoli_exponent_per_shot": 25.8,
    "physical_cat_qubits": 29588,
    "shot_runtime_minutes_rounded": 60,
    "expected_shots": 1.03,
    "expected_total_runtime_minutes": 61.8,
    "physical_qubit_cycles_per_shot": 1.07e14,
    "max_bit_flip_probability_per_qubit_cycle": 9.39e-16,
    "minimum_idle_bit_flip_time_years_reported": 16.9,
    "minimum_mean_photon_number_guide": 17.0,
}

RSA = {
    "physical_cat_qubits": 22593,
    "shot_runtime_hours": 7.84,
    "expected_shots": 9.60,
    "expected_total_runtime_days": 3.14,
    "minimum_idle_bit_flip_time_years_reported": 101,
    "extra_distance3_bit_flip_layer_qubits_approx": 45000,
    "extra_layer_bit_flip_time_hours_approx": 1,
}

FFDLP = {
    "logical_qubits": 208,
    "toffoli_exponent_per_shot": 22.2,
    "physical_cat_qubits": 6656,
    "shot_runtime_minutes": 2.51,
    "expected_shots": 8.44,
    "expected_total_runtime_minutes": 21.2,
    "minimum_idle_bit_flip_time_months_reported": 1.9,
}


def build_report() -> dict[str, Any]:
    pbf = ECDLP["max_bit_flip_probability_per_qubit_cycle"]
    derived_bit_flip_years = (
        ERROR_CORRECTION_CYCLE_SECONDS / (2 * pbf) / SECONDS_PER_YEAR
    )
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "reproducible arithmetic over published cat-qubit resource tables; "
            "not a physical QPU execution or an independently compiled ECDLP circuit"
        ),
        "source": {
            "title": "Shor's algorithm compiled on cat qubits: 22 593 qubits for RSA-2048 in 3.14 days",
            "authors": "Axel Pappalardo et al.",
            "iacr_eprint": "2026/2665",
            "arxiv": "2610.37839",
            "updated": "2026-11-19",
            "url": "https://eprint.iacr.org/2026/2665",
            "pdf": "https://opencryptology.org/2026/2665.pdf",
            "tables": ["Table 1", "Table 2", "Table 31"],
        },
        "architecture": {
            "modality": "superconducting cat qubits",
            "selected_code": "LDPC-cat (13,16) with repetition-cat access/routing layer",
            "error_correction_cycle_seconds": ERROR_CORRECTION_CYCLE_SECONDS,
            "decoder_reaction_seconds": DECODER_REACTION_SECONDS,
            "circuit_level_phase_flip_probability": PHASE_FLIP_PROBABILITY,
            "bit_flip_model": "negligible bit flips for the headline configuration",
        },
        "secp256k1_ecdplp": {
            **ECDLP,
            "toffoli_per_shot_approx": 2 ** ECDLP["toffoli_exponent_per_shot"],
            "derived_minimum_bit_flip_time_years_from_reported_pbf": derived_bit_flip_years,
            "space_efficient_tradeoff": {
                "physical_cat_qubits": 28183,
                "runtime_minutes": 146,
            },
            "interpretation": (
                "The paper gives an upper-bound/resource estimate by reusing "
                "operations compiled for RSA-2048. The ECDLP instance is not "
                "compiled end-to-end to a physical layout and schedule to the "
                "same level as RSA-2048."
            ),
        },
        "rsa2048_reference": {
            **RSA,
            "fully_compiled_to_physical_layout_and_schedule": True,
        },
        "ffdlp512_intermediate_benchmark": FFDLP,
        "bit_flip_sensitivity": {
            "ecdplp_minimum_idle_bit_flip_time_years": 16.9,
            "ecdplp_max_probability_per_qubit_cycle": 9.39e-16,
            "ecdplp_mean_photon_number_guide": 17.0,
            "rsa_minimum_idle_bit_flip_time_years": 101,
            "rsa_extra_layer_estimate": {
                "bit_flip_time_hours": 1,
                "physical_cat_qubits_approx": 45000,
                "applies_to": "RSA-2048 estimate only",
                "ecdplp_extrapolation_performed": False,
            },
            "measured_single_cat_qubit_context": {
                "bit_flip_time_seconds_examples": [15, 22],
                "scope": "single-qubit experiments cited by the paper, not a many-qubit fault-tolerant processor",
                "ecdplp_requirement_to_15_second_ratio_approx": (
                    derived_bit_flip_years * SECONDS_PER_YEAR / 15
                ),
                "warning": "The paper notes that operations and many-qubit integration must preserve the idle bit-flip time; this is not demonstrated at the required scale.",
            },
        },
        "puzzle71_relevance": {
            "requires_public_curve_point": True,
            "published_target": "P2PKH HASH160 address only",
            "directly_solves_puzzle71": False,
            "full_reversible_scalar_multiplication_plus_hash160_oracle_included": False,
        },
        "limitations": [
            "RSA-2048 is the only instance compiled fully to physical layout and schedule; ECDLP and FFDLP reuse compiled operations and are resource estimates/upper bounds.",
            "The ECDLP balanced configuration reports 60 minutes per shot and 1.03 expected shots, for 61.8 expected minutes.",
            "The 16.9-year ECDLP bit-flip-time requirement is distinct from the approximately 101-year RSA-2048 requirement.",
            "The approximately 45,000-qubit distance-3 bit-flip-protection estimate is for RSA-2048; this report does not transfer it to ECDLP.",
            "The paper's ECDLP resource estimate assumes a known public secp256k1 curve point and does not include Puzzle #71's HASH160 preimage oracle.",
            "No cat-qubit QPU executed this circuit; no physical hardware result is claimed.",
            "The architecture's noise, decoder, code, and compilation assumptions differ from trapped-ion and transmon estimates; direct ranking requires a common model.",
        ],
        "safety": {
            "private_key_or_candidate_scalar_search_performed": False,
            "private_key_material_generated_or_stored": False,
            "transactions_constructed_or_signed": False,
            "physical_qpu_jobs_submitted": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/cat_qubit_ecdlp_frontier.json"),
    )
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
