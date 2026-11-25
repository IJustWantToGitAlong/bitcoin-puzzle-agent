"""Reproduce resource arithmetic from arXiv:2611.31585.

This is a paper-data/accounting verifier, not a quantum simulator, ECDLP solver,
or QPU benchmark. It performs no scalar search and generates no private keys.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from decimal import Decimal, getcontext
from pathlib import Path
from typing import Any

getcontext().prec = 40
BASELINE_QUBITS = 1457
BASELINE_TOFFOLI = 39255168
BASELINE_RUNS = 3
TRIALS = 563
ALPHA = Decimal("0.045")

CONFIGS = (
    ("unit_orbit_full_last", "Unit-orbit windows, full last window", 79, 1246, 12626051, "0.2751", "7.24"),
    ("mixed_radix_full_last", "Mixed-radix windows, full last window", 110, 1246, 12264316, "0.2672", "9.80"),
    ("mixed_radix_root_sign", "Mixed-radix windows, root-sign last addition", 102, 1246, 11866224, "0.2585", "8.79"),
)

WINDOWS = (
    {"name": "baseline unsigned 16-bit", "bits": 16, "table_points": 65536, "toffoli": 1392608, "qubits": 1457},
    {"name": "signed 16-bit on borrowed core", "bits": 16, "table_points": 32768, "toffoli": 816538, "qubits": 1244},
    {"name": "unit-orbit W=8", "bits": 16, "table_points": 10924, "toffoli": 780001, "qubits": 1244},
    {"name": "unit-orbit W=9", "bits": 18, "table_points": 43692, "toffoli": 912269, "qubits": 1246},
    {"name": "mixed-radix", "bits": "16.807", "table_points": 19116, "toffoli": 813221, "qubits": 1245},
    {"name": "root-sign last addition", "bits": 18, "table_points": 43692, "toffoli": 514177, "qubits": 1246},
)


def build_report() -> dict[str, Any]:
    baseline_run = BASELINE_QUBITS * BASELINE_TOFFOLI
    baseline_total = BASELINE_RUNS * baseline_run
    baseline_total_toffoli = BASELINE_RUNS * BASELINE_TOFFOLI
    rows = []
    for name, label, runs, qubits, toffoli, reported_b, reported_t in CONFIGS:
        run_volume = qubits * toffoli
        total_volume = runs * run_volume
        total_toffoli = runs * toffoli
        b_ratio = Decimal(run_volume) / Decimal(baseline_run)
        t_ratio = Decimal(total_volume) / Decimal(baseline_total)
        per_run_toffoli_ratio = Decimal(toffoli) / Decimal(BASELINE_TOFFOLI)
        total_toffoli_ratio = Decimal(total_toffoli) / Decimal(baseline_total_toffoli)
        rows.append({
            "id": name, "label": label, "runs": runs,
            "logical_qubits_per_run": qubits, "toffoli_per_run": toffoli,
            "trials_succeeded": TRIALS, "trials_total": TRIALS,
            "largest_run_volume": run_volume, "total_volume": total_volume,
            "total_toffoli": total_toffoli,
            "per_run_toffoli_over_baseline_exact": str(per_run_toffoli_ratio),
            "total_toffoli_over_baseline_exact": str(total_toffoli_ratio),
            "largest_run_over_baseline_exact": str(b_ratio),
            "largest_run_shrink_factor_exact": str(Decimal(1) / b_ratio),
            "total_volume_over_baseline_exact": str(t_ratio),
            "reported_largest_run_ratio": reported_b,
            "reported_total_volume_ratio": reported_t,
            "arithmetic_matches_reported_rounding": (
                b_ratio.quantize(Decimal("0.0001")) == Decimal(reported_b)
                and t_ratio.quantize(Decimal("0.01")) == Decimal(reported_t)
            ),
        })
    lower = ALPHA ** (Decimal(1) / Decimal(TRIALS))
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "reproducible arithmetic over published logical-circuit counts and statistical summaries; no trial or circuit replay performed; not physical QPU execution",
        "source": {
            "paper": "https://arxiv.org/abs/2611.31585",
            "version": "v1",
            "submitted_utc": "2026-11-23T21:29:20Z",
            "pdf_date": "2026-11-25",
            "code_and_data": "https://github.com/a85tract/secp256k1-shor-runs",
            "authors": ["Yicheng Guang", "Yuliang Xiong", "Yueqi Chen", "Xun Gao"],
        },
        "scope": {
            "problem": "secp256k1 ECDLP for a known public curve point",
            "run_definition": "one coherent logical computation from first gate through measurement",
            "per_run_volume": "peak logical qubits multiplied by Toffoli count",
            "total_volume": "sum of per-run volumes including all runs",
            "total_volume_budget": "10 times the total volume of three baseline runs",
            "classical_postprocessing_budget": "2^40 operations",
            "not_scope": "Puzzle #71 address-only HASH160 preimage search",
        },
        "baseline": {
            "runs": BASELINE_RUNS, "logical_qubits_per_run": BASELINE_QUBITS,
            "toffoli_per_run": BASELINE_TOFFOLI,
            "largest_run_volume": baseline_run, "total_volume": baseline_total,
            "total_toffoli": baseline_total_toffoli,
        },
        "configurations": rows,
        "window_options": list(WINDOWS),
        "gain_attribution_reported": {
            "borrowed_point_addition_core_and_select_swap_reads": 2.01,
            "window_optimizations": 1.07,
            "run_splitting": 1.81,
            "combined_largest_run_shrink_approx": 3.87,
            "interpretation": "The borrowed point-addition core contributes most; the new window optimizations add a smaller gain, followed by run splitting.",
        },
        "trial_evidence": {
            "secp256k1_trials_per_configuration": TRIALS,
            "successes_per_configuration": TRIALS,
            "project_reran_trials": False,
            "project_reran_circuit_checks": False,
            "project_reran_gate_stream_replay": False,
            "observed": "563/563 for each configuration",
            "one_sided_exact_binomial_lower_bound": str(lower),
            "one_sided_confidence_before_monte_carlo_budget": "0.955",
            "monte_carlo_confidence_budget_spent": "0.005",
            "joint_confidence_reported": "at least 0.95",
            "paper_reported_joint_success_lower_bound": "at least 0.9945",
            "smaller_curve_exception": "One root-sign trial at 128 bits failed after 9 bad/flagged runs and stopped at the registered 2^40 classical-work budget.",
        },
        "caveats": [
            "The 563/563 trials are pre-registered simulated end-to-end harness trials, not physical QPU runs.",
            "The harness samples ideal run outcome laws and models flagged/bad runs using certified bounds; it is not a noisy physical-device simulation.",
            "The point-addition core is borrowed from a public ECDSA.Fail entry; approximate-addition failures are handled by the paper's run certificate.",
            "The independent audit reproduced resource totals and statistical calculations but did not rerun trials, circuit checks, or gate-stream replay.",
            "Single-qubit rotations are treated as free in the main Toffoli count; the paper bounds 5600 rotations for the smallest run and estimates about 1.5% additional T count at 1e-9 precision.",
            "Physical code distances, physical-qubit counts, routing, architecture, and runtime are outside the paper's scope.",
            "The best design uses 102 separate coherent runs; it reduces the largest run, not total work or processor count.",
            "The seven-level mixed-radix circuits were checked after the full-last-window trials were frozen; authors report no Toffoli or ancilla change.",
        ],
        "puzzle_71_relevance": {
            "published_target": "P2PKH HASH160 address only",
            "shor_requires_public_curve_point": True,
            "directly_solves_current_target": False,
            "private_key_or_candidate_scalar_search_performed": False,
            "note": "This improves logical Shor resources for public-point ECDLP. It does not invert HASH160 or remove the need for a reversible scalar-multiplication plus HASH160 oracle for the current target.",
        },
        "hardware_execution": {
            "physical_qpu_jobs_submitted": False,
            "physical_qpu_execution_claimed": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/shor_run_splitting_frontier.json"))
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if all(row["arithmetic_matches_reported_rounding"] for row in report["configurations"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
