"""Ideal query-count estimates for Grover search; no search is performed.

This module evaluates the mathematical query model only. It does not create,
store, enumerate, or test private-key/candidate-scalar values and does not
synthesize a cryptographic oracle or estimate physical hardware runtime.
"""
import json
import math
from fractions import Fraction
from datetime import datetime, timezone
from pathlib import Path


def estimate_grover_search(search_size: int, marked_items: int = 1) -> dict:
    """Return ideal Grover query estimates for a domain of N with M marked items.

    The optimal fixed-iteration count assumes M is known. With unknown M,
    quantum counting/adaptive schedules add overhead. Classical expected queries
    are for a random order without replacement: E[first marked position]=(N+1)/(M+1).
    """
    if not isinstance(search_size, int) or search_size < 2:
        raise ValueError("search_size must be an integer >= 2")
    if not isinstance(marked_items, int) or not 1 <= marked_items < search_size:
        raise ValueError("marked_items must be an integer in [1, search_size-1]")

    theta = math.asin(math.sqrt(marked_items / search_size))
    # Nearest integer to the usual optimal fixed-iteration expression.
    iterations = max(0, round(math.pi / (4 * theta) - 0.5))
    success_probability = math.sin((2 * iterations + 1) * theta) ** 2
    success_probability_lower_bound = max(
        Fraction(0, 1), Fraction(search_size - 2 * marked_items, search_size - marked_items)
    )
    classical_fraction = Fraction(search_size + 1, marked_items + 1)
    classical_expected = float(classical_fraction)
    classical_exact = (str(classical_fraction.numerator)
                       if classical_fraction.denominator == 1
                       else f"{classical_fraction.numerator}/{classical_fraction.denominator}")
    # A zero-iteration random guess can succeed without a phase-oracle query;
    # expected oracle queries alone then omit external verification.
    quantum_expected_iterations = (iterations / success_probability
                                   if iterations > 0 and success_probability else None)
    ratio = (classical_expected / quantum_expected_iterations
             if quantum_expected_iterations else None)

    return {
        "search_size": str(search_size),
        "marked_items": marked_items,
        "theta_radians": theta,
        "optimal_iterations_assuming_known_M": iterations,
        "single_run_success_probability": success_probability,
        "single_run_success_probability_exact_expression": "sin^2((2r+1)*asin(sqrt(M/N))) with r the nearest integer to pi/(4*theta)-1/2",
        "single_run_success_probability_lower_bound_exact": (
            str(success_probability_lower_bound.numerator)
            if success_probability_lower_bound.denominator == 1
            else f"{success_probability_lower_bound.numerator}/{success_probability_lower_bound.denominator}"
        ),
        "single_run_success_probability_lower_bound_formula": "max(0, (N-2M)/(N-M)); follows from nearest-integer Grover angle and arcsin(x) <= x/sqrt(1-x^2)",
        "single_run_success_probability_float_note": "IEEE-754 double precision can round a probability extremely close to 1 to exactly 1.0; use the exact expression and rational lower bound for interpretation.",
        "classical_expected_queries_random_order": classical_expected,
        "classical_expected_queries_formula": "(N+1)/(M+1)",
        "classical_expected_queries_exact": classical_exact,
        "quantum_expected_phase_oracle_queries_with_restart": quantum_expected_iterations,
        "ideal_query_ratio_classical_over_quantum": ratio,
        "model": "ideal black-box query model; one phase-oracle query per Grover iteration; M known",
    }



def build_component_sensitivity(iterations: int, domain_bits: int = 70,
                                window_bits: int = 16,
                                mean_toffoli_per_windowed_addition: int = 1_684_161,
                                t_gates_per_forward_hash: int = 200_960,
                                standard_t_synthesis_penalty_per_forward_hash: int = 266_970) -> dict:
    """Illustrative component-only cost model, not a full oracle estimate.

    Assumes a fixed-base scalar multiplier uses ceil(domain_bits/window_bits)
    windowed point additions, then compute/uncompute doubles arithmetic and
    hash costs. The component figures are empirical/preprint claims and omit
    comparison, diffuser, error correction, routing, and other overhead.
    """
    if not all(isinstance(x, int) and x > 0 for x in
               (iterations, domain_bits, window_bits,
                mean_toffoli_per_windowed_addition, t_gates_per_forward_hash,
                standard_t_synthesis_penalty_per_forward_hash)):
        raise ValueError("all component-sensitivity inputs must be positive integers")
    windows = (domain_bits + window_bits - 1) // window_bits
    ec_toffoli_per_phase_oracle = 2 * windows * mean_toffoli_per_windowed_addition
    hash_t_per_phase_oracle = 2 * t_gates_per_forward_hash
    standard_hash_t_per_phase_oracle = 2 * (t_gates_per_forward_hash + standard_t_synthesis_penalty_per_forward_hash)
    return {
        "scope": "component-only optimistic sensitivity scenario; not a complete Grover oracle or physical estimate",
        "domain_bits": domain_bits,
        "window_bits_assumed": window_bits,
        "windowed_additions_per_scalar_multiplier": windows,
        "mean_toffoli_per_windowed_point_addition": mean_toffoli_per_windowed_addition,
        "ec_toffoli_per_phase_oracle_compute_uncompute": ec_toffoli_per_phase_oracle,
        "total_ec_toffoli_for_grover_iterations": iterations * ec_toffoli_per_phase_oracle,
        "t_gates_per_forward_p2pkh_hash": t_gates_per_forward_hash,
        "hash_t_gates_per_phase_oracle_compute_uncompute": hash_t_per_phase_oracle,
        "total_hash_t_gates_for_grover_iterations": iterations * hash_t_per_phase_oracle,
        "standard_t_synthesis_penalty_per_forward_hash": standard_t_synthesis_penalty_per_forward_hash,
        "standard_hash_t_gates_per_phase_oracle_compute_uncompute": standard_hash_t_per_phase_oracle,
        "total_standard_hash_t_gates_for_grover_iterations": iterations * standard_hash_t_per_phase_oracle,
        "point_add_source": "https://arxiv.org/abs/2609.09582",
        "hash_source": "https://arxiv.org/abs/2603.25519",
        "point_add_empirical_success_rate_reported": 0.99809,
        "point_add_validation_inputs_reported": 100_000,
        "physical_runtime": None,
        "physical_qubits": None,
        "limitations": [
            "Assumes each 16-bit window needs one point addition and that the published component count transfers to this oracle.",
            "The point-add circuit has empirical validation, not an all-input correctness proof; repeated oracle errors are not modeled.",
            "Hash T gates and point-add Toffolis are different resource metrics and are not combined.",
            "Lookup, compare, diffuser, additional ancillas, depth, error correction, routing, measurements, and physical runtime are omitted.",
        ],
    }

def build_puzzle71_report() -> dict:
    domain = 1 << 70
    single_target = estimate_grover_search(domain, 1)
    generic_hash160 = estimate_grover_search(1 << 160, 1)
    component_sensitivity = build_component_sensitivity(single_target["optimal_iterations_assuming_known_M"])
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "theoretical query-count and component-only sensitivity model; not a full circuit, simulation, or search",
        "puzzle71_restricted_domain": {
            "search_bits": 70,
            "candidate_domain_size": str(domain),
            "marked_items_assumed": 1,
            **single_target,
            "oracle_required_for_this_target": "reversibly compute fixed-base secp256k1 scalar multiplication for a 70-bit input, compressed public-key encoding, SHA-256 then RIPEMD-160 HASH160, compare to the public target, apply phase, and uncompute",
            "oracle_gate_cost": None,
            "oracle_depth": None,
            "physical_runtime": None,
            "physical_qubits": None,
        },
        "component_sensitivity_scenario": component_sensitivity,
        "generic_160_bit_HASH160_preimage_comparison": {
            **generic_hash160,
            "warning": "different domain and oracle: generic hash preimage over 160-bit domain; not the restricted Puzzle #71 scalar interval",
        },
        "limitations": [
            "Assumes exactly one marked input and known marked-item count.",
            "Grover query count excludes reversible oracle gates, oracle uncomputation, diffuser cost, error correction, routing, measurements, and physical runtime.",
            "No candidate scalar/private key was generated, stored, enumerated, or tested.",
            "This is not evidence of quantum advantage on hardware and does not imply practical feasibility.",
        ],
    }


def main() -> None:
    report = build_puzzle71_report()
    output = Path("reports/puzzle71_grover_estimate.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
