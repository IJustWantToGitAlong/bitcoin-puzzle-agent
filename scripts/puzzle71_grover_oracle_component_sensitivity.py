"""Updated component-only sensitivity for a hypothetical Puzzle #71 Grover oracle.

No oracle is synthesized, no candidate scalar is generated, and no search is run.
Point-addition values are literature benchmarks, not project measurements.
"""
import argparse
import json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

# Support both direct execution from the workflow and package imports in tests.
if __package__ in (None, ""):
    from grover_query_estimator import estimate_grover_search
else:
    from scripts.grover_query_estimator import estimate_grover_search

SEARCH_BITS = 70
WINDOW_WIDTH = 16
WINDOWS = (SEARCH_BITS + WINDOW_WIDTH - 1) // WINDOW_WIDTH
LAST_WINDOW_BITS = SEARCH_BITS - (WINDOWS - 1) * WINDOW_WIDTH
HASH_SOURCE = "https://arxiv.org/abs/2603.25519"
HASH_T_PER_FORWARD = 200_960
STANDARD_SYNTHESIS_PENALTY_T_PER_FORWARD = 266_970
POINT_ADDITION_SOURCE = "https://arxiv.org/abs/2609.28882"

SCENARIOS = [
    {
        "name": "Windowed Jump-2",
        "logical_qubits_per_addition": 1_162,
        "mean_executed_toffolis_per_addition": 1_523_000,
        "validation_failures": 215,
        "validation_samples": 100_000,
        "correctness_note": "Observed failures in the frozen fresh-input study; not a correctness candidate.",
    },
    {
        "name": "Windowed ping-pong",
        "logical_qubits_per_addition": 1_338,
        "mean_executed_toffolis_per_addition": 1_128_000,
        "validation_failures": 39,
        "validation_samples": 100_000,
        "correctness_note": "Observed failures in the frozen fresh-input study; not a correctness candidate.",
    },
    {
        "name": "Conservative windowed ping-pong",
        "logical_qubits_per_addition": 1_392,
        "mean_executed_toffolis_per_addition": 1_253_000,
        "validation_failures": 0,
        "validation_samples": 100_000,
        "correctness_note": "Zero sampled failures, but separate schedule analysis found 6/10,000,000 inputs exceeded the 736-round budget; finite sample is not all-input correctness.",
    },
    {
        "name": "Targeted zero-payload repair",
        "logical_qubits_per_addition": 1_419,
        "mean_executed_toffolis_per_addition": 1_356_324.32985,
        "validation_failures": 0,
        "validation_samples": 100_000,
        "correctness_note": "No failures in a fresh 100,000-input study, but structured supported-input counterexamples remain; no coherent error bound.",
    },
]


def _decimal_string(value):
    value = Decimal(value)
    return format(value, "f")


def build_report():
    grover = estimate_grover_search(1 << SEARCH_BITS, 1)
    iterations = int(grover["optimal_iterations_assuming_known_M"])
    scenarios = []
    for scenario in SCENARIOS:
        mean = Decimal(str(scenario["mean_executed_toffolis_per_addition"]))
        per_oracle = mean * WINDOWS * 2  # scalar multiplication compute + uncompute
        total = per_oracle * iterations
        scenarios.append({
            **scenario,
            "point_addition_windows_per_70_bit_scalar": WINDOWS,
            "last_window_bits": LAST_WINDOW_BITS,
            "ec_toffolis_per_phase_oracle_compute_uncompute": _decimal_string(per_oracle),
            "ec_toffolis_across_ideal_grover_iterations": _decimal_string(total),
            "classification": "component sensitivity only; not a complete oracle",
        })

    relative_phase_hash_t_per_oracle = HASH_T_PER_FORWARD * 2
    standard_hash_t_per_forward = HASH_T_PER_FORWARD + STANDARD_SYNTHESIS_PENALTY_T_PER_FORWARD
    standard_hash_t_per_oracle = standard_hash_t_per_forward * 2
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "literature-based component sensitivity; no full Grover oracle or QPU execution",
        "search_bits": SEARCH_BITS,
        "candidate_count": str(1 << SEARCH_BITS),
        "marked_items_assumed": 1,
        "ideal_grover_iterations": iterations,
        "point_addition_source": POINT_ADDITION_SOURCE,
        "window_model": {
            "width_bits": WINDOW_WIDTH,
            "windows": WINDOWS,
            "last_window_bits": LAST_WINDOW_BITS,
            "assumption": "Every window is assigned the full 16-bit point-addition cost, including the final partial 6-bit window; this is a deliberately conservative cost assumption for the component.",
        },
        "point_addition_scenarios": scenarios,
        "hash_component": {
            "source": HASH_SOURCE,
            "forward_hash_relative_phase_t_gates": HASH_T_PER_FORWARD,
            "compute_uncompute_relative_phase_t_gates_per_oracle": relative_phase_hash_t_per_oracle,
            "total_relative_phase_t_gates_across_ideal_grover_iterations": str(relative_phase_hash_t_per_oracle * iterations),
            "standard_synthesis_penalty_t_gates_per_forward_hash": STANDARD_SYNTHESIS_PENALTY_T_PER_FORWARD,
            "forward_hash_standard_synthesis_t_gates": standard_hash_t_per_forward,
            "compute_uncompute_standard_synthesis_t_gates_per_oracle": standard_hash_t_per_oracle,
            "total_standard_synthesis_t_gates_across_ideal_grover_iterations": str(standard_hash_t_per_oracle * iterations),
            "limitations": "Hash T-gates are separate from elliptic-curve Toffoli counts. Comparison, phase marking, diffuser, extra gates, depth, fault tolerance, and physical costs are omitted.",
        },
        "limitations": [
            "Uses a 70-bit fixed-base scalar multiplication with five 16-bit windows; the last window is only 6 bits but is assigned the full cost.",
            "Point-addition mean executed Toffolis are sample averages, not deterministic all-input costs or coherent error bounds.",
            "The source paper reports structured counterexamples; finite validation cannot establish a correct reversible point-addition unitary for the full oracle.",
            "These figures omit the full reversible scalar-multiplication control, comparison, phase-marking, HASH160 integration, diffuser, routing, fault tolerance, and circuit depth.",
            "Toffoli counts and T-gate counts are separate resources and are not added together.",
            "No private-key/candidate-scalar search, oracle synthesis, or hardware job is performed.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="reports/puzzle71_grover_oracle_component_sensitivity.json")
    args = parser.parse_args()
    report = build_report()
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
