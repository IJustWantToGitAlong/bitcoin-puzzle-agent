"""Validate exact arithmetic and scope labels in the external Shor ECDLP snapshot."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SNAPSHOT = ROOT / "reports" / "external_shor_ecdlp_snapshot.json"
DEFAULT_OUTPUT = ROOT / "reports" / "external_shor_ecdlp_snapshot_validation.json"
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def load_snapshot(path: Path = DEFAULT_SNAPSHOT) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("External Shor snapshot must be a JSON object.")
    return data


def verify_snapshot(data: dict[str, Any]) -> dict[str, Any]:
    candidate = data["candidate_submission"]
    promoted = data["official_promoted_record_at_snapshot"]
    baseline = data["naive_baseline"]
    limits = {
        "gate_slots": candidate["gate_slots_limit"],
        "measurements": candidate["measurements_limit"],
    }

    candidate_score = int(candidate["score_exact"])
    if candidate["score_metric"] != "logical_qubits_times_t_model":
        raise ValueError("Full Shor candidate must use logical_qubits_times_t_model.")
    if candidate["qubits"] * candidate["t_model"] != candidate_score:
        raise ValueError("Full Shor candidate score does not equal qubits × T-model.")
    if candidate["accepted_by_lean_judge"] is not True or candidate["merged_to_master"] is not True:
        raise ValueError("Candidate must be accepted by the Lean judge and merged to master.")
    if candidate["officially_promoted"] is not False:
        raise ValueError("Snapshot must preserve the candidate's not-yet-promoted status.")
    if candidate["success_probability_lower_bound"] < 0.99:
        raise ValueError("Candidate success lower bound is below 99%.")
    if set(candidate["axioms"]) - STANDARD_AXIOMS:
        raise ValueError("Candidate axiom list contains a nonstandard axiom.")
    if candidate["measurements"] > limits["measurements"]:
        raise ValueError("Candidate measurement bound exceeds the challenge limit.")
    if candidate["non_clifford_derived_upper_bound"] != limits["gate_slots"]:
        raise ValueError("Derived non-Clifford upper bound must be labelled against the gate-slot limit.")

    promoted_score = int(promoted["score_exact"])
    if promoted["qubits"] * promoted["t_model"] != promoted_score:
        raise ValueError("Promoted record score does not equal qubits × T-model.")
    if candidate_score >= promoted_score:
        raise ValueError("Candidate is not below the promoted record; recheck the snapshot status.")

    naive_score = int(baseline["score_exact"])
    if baseline["qubits"] * baseline["t_model"] != naive_score:
        raise ValueError("Naive baseline score does not equal qubits × T-model.")

    reduction = (promoted_score - candidate_score) / promoted_score * 100
    improvement = naive_score / candidate_score
    derived = data["derived_comparisons"]
    if abs(reduction - derived["candidate_reduction_vs_promoted_percent"]) > 1e-9:
        raise ValueError("Candidate reduction percentage is inconsistent.")
    if abs(improvement - derived["candidate_improvement_factor_vs_naive"]) > 1e-6:
        raise ValueError("Candidate-to-Naive improvement factor is inconsistent.")

    point_addition = data["separate_point_addition_benchmarks"]
    if len(point_addition) < 2:
        raise ValueError("At least two distinct point-addition benchmark records are expected.")
    for record in point_addition:
        if record["score_metric"] != "qubits_times_toffoli":
            raise ValueError("Point-addition records must retain their separate qubits × Toffoli metric.")
        if record["qubits"] * record["toffoli"] != int(record["score_exact"]):
            raise ValueError(f"Point-addition score mismatch for {record['challenge']}.")
        if "not a complete Shor" not in record["scope"]:
            raise ValueError(f"Point-addition scope is not clearly distinguished for {record['challenge']}.")

    if data["puzzle_71_relevance"]["private_key_search_performed"] is not False:
        raise ValueError("Snapshot must explicitly confirm that no private-key search was performed.")
    if "HASH160" not in data["puzzle_71_relevance"]["published_target_type"]:
        raise ValueError("Puzzle #71 target type must remain address-only HASH160.")

    return {
        "snapshot_utc": data["snapshot_utc"],
        "candidate_score_exact": str(candidate_score),
        "official_promoted_score_exact": str(promoted_score),
        "candidate_reduction_vs_promoted_percent": round(reduction, 9),
        "candidate_improvement_factor_vs_naive": round(improvement, 3),
        "candidate_accepted_and_merged": True,
        "candidate_officially_promoted": False,
        "point_addition_scope_separation": True,
        "puzzle_71_remains_address_only": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_SNAPSHOT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    result = verify_snapshot(load_snapshot(args.input))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
