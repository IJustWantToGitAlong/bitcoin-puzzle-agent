"""Small ideal Grover state-vector simulation on a generic toy search domain.

This does not implement a cryptographic oracle or generate candidate keys.
"""
import json
import math
from datetime import datetime, timezone
from pathlib import Path

from grover_query_estimator import estimate_grover_search


def simulate_grover(n_qubits: int, marked_indices, iterations: int) -> dict:
    """Simulate amplitude amplification for a small generic marked-index set."""
    if not isinstance(n_qubits, int) or n_qubits < 1:
        raise ValueError("n_qubits must be an integer >= 1")
    if not isinstance(iterations, int) or iterations < 0:
        raise ValueError("iterations must be a nonnegative integer")
    size = 1 << n_qubits
    marked = set(marked_indices)
    if not marked or any(not isinstance(i, int) or i < 0 or i >= size for i in marked):
        raise ValueError("marked_indices must be nonempty valid integer indices")
    if len(marked) >= size:
        raise ValueError("at least one unmarked state is required")

    amplitude = 1.0 / math.sqrt(size)
    state = [amplitude] * size
    for _ in range(iterations):
        # Phase oracle: flip amplitudes of marked basis states.
        for i in marked:
            state[i] = -state[i]
        # Diffuser: reflection around the uniform state.
        mean = sum(state) / size
        state = [2.0 * mean - value for value in state]

    probability = sum(state[i] ** 2 for i in marked)
    total_probability = sum(value ** 2 for value in state)
    return {
        "n_qubits": n_qubits,
        "search_size": size,
        "marked_count": len(marked),
        "iterations": iterations,
        "success_probability": probability,
        "total_state_probability": total_probability,
        "state_vector": state,
        "simulation": "ideal generic toy state-vector; no crypto oracle or hardware noise",
    }


def build_report() -> dict:
    n_qubits = 4
    size = 1 << n_qubits
    marked = [3]
    estimate = estimate_grover_search(size, len(marked))
    result = simulate_grover(n_qubits, marked, estimate["optimal_iterations_assuming_known_M"])
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "ideal toy simulation; not Puzzle #71 cryptographic-oracle simulation or QPU measurement",
        "search": {"qubits": n_qubits, "domain_size": size, "marked_indices": marked},
        "iterations": estimate["optimal_iterations_assuming_known_M"],
        "theoretical_success_probability": estimate["single_run_success_probability"],
        "simulated_success_probability": result["success_probability"],
        "state_probability_sum": result["total_state_probability"],
        "classical_expected_queries": estimate["classical_expected_queries_exact"],
        "limitations": [
            "The toy oracle flips one generic index; it does not compute secp256k1, HASH160, or any private-key predicate.",
            "Only a small ideal state vector is simulated. No physical noise, compilation, or hardware is modeled.",
        ],
    }


def main() -> None:
    report = build_report()
    output = Path("reports/grover_toy_simulation.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
