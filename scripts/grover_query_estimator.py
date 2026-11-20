"""Ideal query-count estimates for Grover search; no search is performed.

This module evaluates the mathematical query model only. It does not create,
store, enumerate, or test private-key/candidate-scalar values and does not
synthesize a cryptographic oracle or estimate physical hardware runtime.
"""
import json
import math
from datetime import datetime, timezone
from pathlib import Path


def estimate_grover_search(search_size: int, marked_items: int = 1) -> dict:
    """Return ideal Grover query estimates for a domain of N with M marked items.

    The optimal fixed-iteration count assumes M is known. With unknown M,
    quantum counting/adaptive schedules add overhead. Classical expected queries
    are for a random order without replacement (N/(M+1)).
    """
    if not isinstance(search_size, int) or search_size < 2:
        raise ValueError("search_size must be an integer >= 2")
    if not isinstance(marked_items, int) or not 1 <= marked_items < search_size:
        raise ValueError("marked_items must be an integer in [1, search_size-1]")

    theta = math.asin(math.sqrt(marked_items / search_size))
    # Nearest integer to the usual optimal fixed-iteration expression.
    iterations = max(0, round(math.pi / (4 * theta) - 0.5))
    success_probability = math.sin((2 * iterations + 1) * theta) ** 2
    divisor = marked_items + 1
    classical_expected = search_size / divisor
    classical_exact = (str(search_size // divisor) if search_size % divisor == 0
                       else f"{search_size}/{divisor}")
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
        "classical_expected_queries_random_order": classical_expected,
        "classical_expected_queries_exact": classical_exact,
        "quantum_expected_phase_oracle_queries_with_restart": quantum_expected_iterations,
        "ideal_query_ratio_classical_over_quantum": ratio,
        "model": "ideal black-box query model; one phase-oracle query per Grover iteration; M known",
    }


def build_puzzle71_report() -> dict:
    domain = 1 << 70
    single_target = estimate_grover_search(domain, 1)
    generic_hash160 = estimate_grover_search(1 << 160, 1)
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "theoretical query-count calculation only; not a circuit, simulation, or search",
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
