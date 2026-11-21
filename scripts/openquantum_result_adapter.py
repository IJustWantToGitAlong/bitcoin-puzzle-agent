"""Normalize Open Quantum count records into the portable result schema.

This adapter consumes downloaded job counts only. It never submits hardware jobs.
"""
import argparse
import json
from pathlib import Path


def normalize_openquantum_counts(
    input_data,
    manifest,
    device_name,
    shots_per_circuit,
    execution_type="hardware",
    is_physical=False,
    provider="Open Quantum (Quantum Rings)",
    technology="unknown",
    execution_plan="public",
    queue_priority="standard",
    credits_spent=None,
    billing_verified=False,
    source_commit=None,
    device_qubit_count=None,
):
    if not isinstance(shots_per_circuit, int) or shots_per_circuit < 1:
        raise ValueError("shots_per_circuit must be a positive integer")
    if execution_type not in ("hardware", "simulator"):
        raise ValueError("execution_type must be hardware or simulator")
    if execution_type == "hardware" and not is_physical:
        raise ValueError("hardware results must be explicitly marked physical")
    if execution_type == "simulator" and is_physical:
        raise ValueError("simulator results cannot be marked physical")
    if credits_spent is not None and (not isinstance(credits_spent, (int, float)) or credits_spent < 0):
        raise ValueError("credits_spent must be a non-negative number or None")
    if billing_verified and credits_spent is None:
        raise ValueError("billing_verified requires credits_spent metadata")
    if device_qubit_count is not None and (not isinstance(device_qubit_count, int) or device_qubit_count < 1):
        raise ValueError("device_qubit_count must be a positive integer or None")

    circuits = manifest.get("circuits", [])
    circuit_count = int(manifest.get("circuit_count", len(circuits)))
    if not circuits or circuit_count != len(circuits):
        raise ValueError("manifest has no circuits or circuit_count does not match")
    by_id = {c["circuit_id"]: c for c in circuits}
    if len(by_id) != len(circuits):
        raise ValueError("manifest contains duplicate circuit IDs")

    records = input_data.get("jobs", input_data) if isinstance(input_data, dict) else input_data
    if not isinstance(records, list):
        raise ValueError("input must be a list of job records or an object with a jobs list")

    parsed = []
    seen = set()
    for record in records:
        circuit_id = record.get("circuit_id")
        if circuit_id not in by_id:
            raise ValueError(f"unknown circuit_id: {circuit_id!r}")
        repetition = record.get("repetition")
        if not isinstance(repetition, int) or repetition < 1:
            raise ValueError("repetition must be a positive integer")
        key = (repetition, circuit_id)
        if key in seen:
            raise ValueError(f"duplicate circuit record: {key}")
        seen.add(key)
        job_id = record.get("job_id")
        if not isinstance(job_id, str) or not job_id:
            raise ValueError(f"missing job_id for {circuit_id}")
        counts = record.get("counts")
        if not isinstance(counts, dict) or not counts:
            raise ValueError(f"missing counts for {circuit_id}")
        metadata = by_id[circuit_id]
        expected_width = len(metadata.get("qubits_measured", []))
        clean_counts = {}
        for bitstring, count in counts.items():
            if not isinstance(bitstring, str) or len(bitstring) != expected_width or any(bit not in "01" for bit in bitstring):
                raise ValueError(f"invalid bitstring width/content for {circuit_id}: {bitstring!r}")
            if not isinstance(count, int) or count < 0:
                raise ValueError(f"count must be a non-negative integer for {circuit_id}")
            if count:
                clean_counts[bitstring] = count
        if sum(clean_counts.values()) != shots_per_circuit:
            raise ValueError(f"shot count mismatch for {circuit_id}: {sum(clean_counts.values())} != {shots_per_circuit}")
        parsed.append((repetition, circuit_id, job_id, clean_counts))

    if not parsed:
        raise ValueError("no job records provided")
    repetitions = max(item[0] for item in parsed)
    expected_ids = set(by_id)
    for rep in range(1, repetitions + 1):
        observed = {circuit_id for r, circuit_id, _, _ in parsed if r == rep}
        if observed != expected_ids:
            missing = sorted(expected_ids - observed)
            extra = sorted(observed - expected_ids)
            raise ValueError(f"repetition {rep} is incomplete; missing={missing}, extra={extra}")

    parsed.sort(key=lambda item: (item[0], list(by_id).index(item[1])))
    raw_counts = []
    job_ids = []
    for repetition, circuit_id, job_id, counts in parsed:
        metadata = by_id[circuit_id]
        normalized_record = {
            "circuit_id": circuit_id,
            "repetition": repetition,
            "job_id": job_id,
            "role": metadata["role"],
            "basis": metadata.get("basis"),
            "qubit": metadata.get("qubit"),
            "counts": counts,
        }
        if "prepared_bit" in metadata:
            normalized_record["prepared_bit"] = metadata["prepared_bit"]
        raw_counts.append(normalized_record)
        if job_id not in job_ids:
            job_ids.append(job_id)

    billing_status = "covered_by_credits" if billing_verified and credits_spent is not None else "unknown"
    billing_notes = (
        "Open Quantum credit units are not USD. Credits spent are recorded only from supplied metadata; "
        "billing verification is asserted only when billing_verified is explicitly true."
    )
    experiment = manifest.get("experiment", "Portable Bell tomography")
    measurement_settings = [
        circuit["basis"] for circuit in circuits
        if circuit.get("role") == "measurement"
    ]
    result = {
        "schema_version": "1.0.0",
        "experiment_id": f"openquantum-{device_name}-bell-tomography",
        "source_commit": source_commit,
        "provider": provider,
        "device": {
            "name": device_name,
            "architecture": "gate_model" if execution_type == "hardware" else "simulator",
            "technology": technology,
            "is_physical": bool(is_physical),
            "qubit_count": device_qubit_count,
        },
        "experiment": {
            "name": "Two-qubit Bell-state tomography",
            "family": "state_tomography",
            "description": experiment,
            "repetitions": repetitions,
            "circuits_per_repetition": circuit_count,
            "shots_per_circuit": shots_per_circuit,
            "total_shots": len(raw_counts) * shots_per_circuit,
            "qubits_used": 2,
            "measurement_settings": measurement_settings,
        },
        "execution": {
            "execution_type": execution_type,
            "started_at": input_data.get("started_at") if isinstance(input_data, dict) else None,
            "completed_at": input_data.get("completed_at") if isinstance(input_data, dict) else None,
            "job_ids": job_ids,
            "qpu_runtime_seconds": None,
            "billing": {
                "amount_usd": None,
                "status": billing_status,
                "verified": bool(billing_verified),
                "notes": billing_notes,
            },
            "quota": {
                "plan": f"Open Quantum {execution_plan.title()} Compute" if execution_plan in ("public", "private") else execution_plan,
                "limit_minutes": None,
                "window_days": None,
                "usage_verified": False,
                "usage_minutes_before": None,
                "usage_minutes_after": None,
                "verified_at": None,
            },
        },
        "environment": {
            "sdk_versions": {},
            "compiler": None,
            "optimization_level": None,
            "circuit_hashes": [],
            "calibration_timestamp": None,
        },
        "results": {
            "raw_counts": raw_counts,
            "samples": [],
            "metrics": [],
            "summary": {
                "tomography_metrics_pending": True,
                "count_records_validated": len(raw_counts),
                "shots_per_record_verified": shots_per_circuit,
            },
        },
        "limitations": [
            "Raw counts are preserved; tomography metrics and uncertainty have not yet been calculated.",
            "Bitstring ordering is preserved exactly as downloaded; provider-specific mapping must be verified before analysis.",
            "QPU runtime, account quota, and credit balance are not inferred from job outputs.",
            "Billing/credit status is unknown unless explicit verification metadata is supplied.",
            "No hardware job is submitted by this adapter.",
        ],
        "provider_metadata": {
            "platform": "Open Quantum",
            "execution_plan": execution_plan,
            "queue_priority": queue_priority,
            "credits_spent": credits_spent,
            "billing_verified": bool(billing_verified),
        },
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="JSON list of circuit job records or {jobs: [...]}")
    parser.add_argument("--manifest", required=True, help="portable Bell QASM manifest")
    parser.add_argument("--output", required=True)
    parser.add_argument("--device", required=True)
    parser.add_argument("--provider", default="Open Quantum (Quantum Rings)")
    parser.add_argument("--technology", default="unknown")
    parser.add_argument("--device-qubit-count", type=int)
    parser.add_argument("--shots", required=True, type=int)
    parser.add_argument("--execution-type", choices=("hardware", "simulator"), default="hardware")
    parser.add_argument("--physical", action="store_true", help="Explicitly confirm that this was a physical QPU")
    parser.add_argument("--execution-plan", choices=("public", "private"), default="public")
    parser.add_argument("--queue-priority", choices=("standard", "priority", "instant"), default="standard")
    parser.add_argument("--credits-spent", type=float)
    parser.add_argument("--billing-verified", action="store_true")
    parser.add_argument("--source-commit")
    args = parser.parse_args()

    input_data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    result = normalize_openquantum_counts(
        input_data, manifest, args.device, args.shots,
        execution_type=args.execution_type, is_physical=args.physical,
        provider=args.provider, technology=args.technology,
        execution_plan=args.execution_plan, queue_priority=args.queue_priority,
        credits_spent=args.credits_spent, billing_verified=args.billing_verified,
        source_commit=args.source_commit, device_qubit_count=args.device_qubit_count,
    )
    from scripts.quantum_result_adapter import validate_schema
    validate_schema(result, "schemas/quantum-experiment-result.schema.json")
    Path(args.output).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Normalized {len(result['results']['raw_counts'])} raw-count entries; schema validation passed.")


if __name__ == "__main__":
    main()
