"""Normalize IBM Bell tomography JSON into the provider-neutral result schema."""
import argparse
import json
from pathlib import Path


def _count_map(values, bit_width=2):
    return {format(i, f"0{bit_width}b"): int(count) for i, count in enumerate(values) if int(count) > 0}


def _metric(name, value, unit, estimator, interval=None, notes=""):
    return {
        "name": name,
        "value": float(value),
        "unit": unit,
        "estimator": estimator,
        "confidence_level": 0.95 if interval is not None else None,
        "confidence_interval": [float(interval[0]), float(interval[1])] if interval is not None else None,
        "notes": notes,
    }


def normalize_ibm_tomography(report, bootstrap=None, source_commit=None):
    backend = report.get("backend", "unknown")
    created = report.get("created_utc")
    runs = report.get("runs", [])
    if not runs:
        raise ValueError("Tomography input has no repetition data.")
    raw_counts, job_ids = [], []
    for run in runs:
        rep, job_id = int(run["repetition"]), run.get("job_id")
        if job_id:
            job_ids.append(str(job_id))
        for basis, values in run.get("tomography_counts_q1q0", {}).items():
            raw_counts.append({
                "circuit_id": f"tom_{basis}", "repetition": rep, "job_id": job_id,
                "role": "measurement", "basis": basis, "counts": _count_map(values),
            })
        for key, values in run.get("calibration_counts_observed0_1", {}).items():
            qtoken, basis, prepared = key.split("_")
            raw_counts.append({
                "circuit_id": f"cal_{key}", "repetition": rep, "job_id": job_id,
                "role": "calibration", "basis": basis, "qubit": int(qtoken[1:]),
                "prepared_bit": int(prepared), "counts": _count_map(values, 1),
            })

    metrics = []
    metric_definitions = [
        ("raw_bell_phi_plus_fidelity", "mean_raw_fidelity", "raw_fidelity_95pct_t_confidence_interval",
         "repetition-level linear inversion", "Raw reconstruction may be nonphysical."),
        ("readout_corrected_bell_phi_plus_fidelity", "mean_readout_corrected_fidelity",
         "readout_corrected_fidelity_95pct_t_confidence_interval", "readout-corrected linear inversion",
         "Diagnostic only; may exceed 1 or have negative eigenvalues."),
        ("physical_mle_bell_phi_plus_fidelity", "mean_mle_fidelity", "mle_fidelity_95pct_t_confidence_interval",
         "physical maximum-likelihood estimate", "MLE is constrained to a physical density matrix."),
    ]
    for name, value_key, ci_key, estimator, notes in metric_definitions:
        value = report.get(value_key)
        if value is not None:
            metrics.append(_metric(name, value, "fidelity", estimator, report.get(ci_key), notes))

    if bootstrap:
        point = bootstrap.get("point_estimate_from_pooled_counts", {})
        intervals = bootstrap.get("percentile_95pct_confidence_intervals", {})
        for name in ("bell_phi_plus_fidelity", "purity", "concurrence", "negativity", "minimum_density_eigenvalue"):
            if name in point:
                metrics.append(_metric(
                    f"joint_bootstrap_{name}", point[name], "dimensionless",
                    "pooled-count joint cluster/multinomial bootstrap", intervals.get(name),
                    "Percentile interval; calibration matrices recomputed per replicate.",
                ))

    result = {
        "schema_version": "1.0.0",
        "experiment_id": f"{backend}-bell-tomography-{created or 'unknown-time'}",
        "source_commit": source_commit,
        "provider": "IBM Quantum",
        "device": {
            "name": backend, "architecture": "gate_model", "technology": "superconducting",
            "is_physical": True, "qubit_count": None,
        },
        "experiment": {
            "name": "Two-qubit Bell-state tomography", "family": "state_tomography",
            "description": "Nine Pauli measurement bases with per-qubit basis/prepared-bit readout calibration.",
            "repetitions": int(report.get("repetitions", len(runs))),
            "circuits_per_repetition": int(report.get("circuits_per_repetition", 21)),
            "shots_per_circuit": int(report.get("shots_per_circuit", 1024)),
            "total_shots": int(report.get("total_shots", 0)), "qubits_used": 2,
            "measurement_settings": list(report.get("measurement_bases", [])),
        },
        "execution": {
            "execution_type": "hardware", "started_at": None, "completed_at": created,
            "job_ids": job_ids, "qpu_runtime_seconds": None,
            "billing": {
                "amount_usd": 0, "status": "free_plan", "verified": False,
                "notes": "IBM Open Plan; the artifact does not contain measured runtime or a billing statement.",
            },
            "quota": {
                "plan": "IBM Quantum Open Plan", "limit_minutes": 10, "window_days": 28,
                "usage_verified": False, "usage_minutes_before": None, "usage_minutes_after": None,
                "verified_at": None,
            },
        },
        "environment": {
            "sdk_versions": {}, "compiler": "Qiskit preset pass manager (optimization level 1)",
            "optimization_level": 1, "circuit_hashes": [], "calibration_timestamp": None,
        },
        "results": {
            "raw_counts": raw_counts, "samples": [], "metrics": metrics,
            "summary": {
                "all_mle_optimizers_converged": report.get("all_mle_optimizers_converged"),
                "bootstrap_samples_successful": bootstrap.get("bootstrap_samples_successful") if bootstrap else None,
                "bootstrap_samples_requested": bootstrap.get("bootstrap_samples_requested") if bootstrap else None,
            },
        },
        "limitations": [
            "This characterizes Bell-state preparation/measurement, not Bitcoin Puzzle #71.",
            "QPU runtime and remaining account quota were not recorded in the raw artifact.",
            "Readout-corrected linear inversion is diagnostic and can yield nonphysical values.",
            "Intervals do not include all systematic errors, calibration-preparation error, or within-run drift.",
        ],
        "provider_metadata": {
            "backend_operational": report.get("backend_operational"),
            "order_seed": report.get("order_seed"),
            "mean_raw_fidelity": report.get("mean_raw_fidelity"),
            "mean_mle_fidelity": report.get("mean_mle_fidelity"),
            "bootstrap_seed": bootstrap.get("seed") if bootstrap else None,
        },
    }
    return result


def validate_schema(result, schema_path):
    try:
        import jsonschema
    except ImportError as exc:
        raise RuntimeError("Install jsonschema to validate the portable result schema.") from exc
    schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    jsonschema.validate(result, schema)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--bootstrap")
    parser.add_argument("--output", required=True)
    parser.add_argument("--schema", default="schemas/quantum-experiment-result.schema.json")
    parser.add_argument("--source-commit")
    args = parser.parse_args()
    raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
    bootstrap = json.loads(Path(args.bootstrap).read_text(encoding="utf-8")) if args.bootstrap else None
    result = normalize_ibm_tomography(raw, bootstrap, args.source_commit)
    validate_schema(result, args.schema)
    Path(args.output).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Normalized {len(result['results']['raw_counts'])} raw-count entries; schema validation passed.")


if __name__ == "__main__":
    main()
