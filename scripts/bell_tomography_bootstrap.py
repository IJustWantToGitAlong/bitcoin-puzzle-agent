"""Joint cluster/multinomial bootstrap for two-qubit Bell tomography.

Requires raw per-repetition tomography and readout-calibration counts in the
JSON artifact produced by ibm_quantum_bell_tomography.py. No hardware access.
"""
import argparse
import json
import os
from pathlib import Path

import numpy as np

from bell_state_mle import reconstruct_mle

BASES = "XYZ"
BOOTSTRAP_SAMPLES = int(os.getenv("BOOTSTRAP_SAMPLES", "400"))
BOOTSTRAP_SEED = int(os.getenv("BOOTSTRAP_SEED", "20261119"))


def _pooled_counts(runs, selected):
    tom = {a + b: np.zeros(4, dtype=np.int64) for a in BASES for b in BASES}
    cal = {f"q{q}_{basis}_{bit}": np.zeros(2, dtype=np.int64)
           for q in (0, 1) for basis in BASES for bit in (0, 1)}
    for index in selected:
        run = runs[int(index)]
        if "tomography_counts_q1q0" not in run or "calibration_counts_observed0_1" not in run:
            raise ValueError(
                "This artifact predates raw-count retention. A new manual "
                "tomography run is required; summary density matrices cannot "
                "support a valid joint calibration bootstrap."
            )
        for key in tom:
            values = np.asarray(run["tomography_counts_q1q0"][key], dtype=np.int64)
            if values.shape != (4,):
                raise ValueError(f"Invalid tomography counts for {key}.")
            tom[key] += values
        for key in cal:
            values = np.asarray(run["calibration_counts_observed0_1"][key], dtype=np.int64)
            if values.shape != (2,):
                raise ValueError(f"Invalid calibration counts for {key}.")
            cal[key] += values
    return tom, cal


def _fit_from_counts(tom_counts, cal_counts):
    distributions = {}
    for key, counts in tom_counts.items():
        total = int(counts.sum())
        if total <= 0:
            raise ValueError(f"No pooled tomography counts for {key}.")
        distributions[key] = counts / total

    calibrations = {}
    for q in (0, 1):
        for basis in BASES:
            matrix = np.zeros((2, 2), dtype=float)
            for true_bit in (0, 1):
                counts = cal_counts[f"q{q}_{basis}_{true_bit}"]
                total = int(counts.sum())
                if total <= 0:
                    raise ValueError(f"No calibration counts for q{q}/{basis}/{true_bit}.")
                matrix[:, true_bit] = counts / total
            calibrations[(q, basis)] = matrix

    fit = reconstruct_mle(distributions, calibrations)
    if not fit["converged"]:
        raise RuntimeError("MLE optimizer did not converge: " + fit["optimizer_message"])
    rho = (np.asarray(fit["rho_real"]) + 1j * np.asarray(fit["rho_imag"]))
    return fit, rho


def _partial_transpose(rho, subsystem=1):
    tensor = rho.reshape(2, 2, 2, 2)
    if subsystem == 0:
        tensor = tensor.transpose(2, 1, 0, 3)
    else:
        tensor = tensor.transpose(0, 3, 2, 1)
    return tensor.reshape(4, 4)


def _concurrence(rho):
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    spin_flip = np.kron(sy, sy)
    rho_tilde = spin_flip @ rho.conj() @ spin_flip
    eigenvalues = np.linalg.eigvals(rho @ rho_tilde)
    roots = np.sqrt(np.clip(np.real_if_close(eigenvalues).real, 0.0, None))
    roots.sort()
    return float(max(0.0, roots[-1] - roots[-2] - roots[-3] - roots[-4]))


def _negativity(rho):
    eigenvalues = np.linalg.eigvalsh(_partial_transpose(rho))
    return float(np.sum(np.abs(eigenvalues[eigenvalues < 0])))


def _metrics(fit, rho):
    return {
        "bell_phi_plus_fidelity": float(fit["bell_phi_plus_fidelity"]),
        "purity": float(fit["purity"]),
        "concurrence": _concurrence(rho),
        "negativity": _negativity(rho),
        "minimum_density_eigenvalue": float(np.linalg.eigvalsh(rho).min()),
    }


def analyze(input_path, output_path, samples=BOOTSTRAP_SAMPLES, seed=BOOTSTRAP_SEED):
    report = json.loads(Path(input_path).read_text(encoding="utf-8"))
    runs = report.get("runs", [])
    if len(runs) < 2:
        raise ValueError("At least two independent repetition batches are required.")
    if samples < 100:
        raise ValueError("Use at least 100 bootstrap samples.")

    rng = np.random.default_rng(seed)
    all_indices = np.arange(len(runs))
    pooled_tom, pooled_cal = _pooled_counts(runs, all_indices)
    point_fit, point_rho = _fit_from_counts(pooled_tom, pooled_cal)
    point = _metrics(point_fit, point_rho)

    draws = {key: [] for key in point}
    failures = []
    for b in range(samples):
        # Resample whole acquisition repetitions to preserve run-to-run drift,
        # then independently resample each multinomial outcome distribution.
        selected = rng.choice(all_indices, size=len(all_indices), replace=True)
        tom_counts, cal_counts = _pooled_counts(runs, selected)
        for key, counts in tom_counts.items():
            tom_counts[key] = rng.multinomial(int(counts.sum()), counts / counts.sum())
        for key, counts in cal_counts.items():
            cal_counts[key] = rng.multinomial(int(counts.sum()), counts / counts.sum())
        try:
            fit, rho = _fit_from_counts(tom_counts, cal_counts)
            metrics = _metrics(fit, rho)
            for key, value in metrics.items():
                draws[key].append(value)
        except Exception as exc:
            failures.append({"replicate": b, "error": f"{type(exc).__name__}: {exc}"})

    successful = len(draws["bell_phi_plus_fidelity"])
    if successful < max(100, int(samples * 0.95)):
        raise RuntimeError(
            f"Only {successful}/{samples} bootstrap fits succeeded; refusing "
            "to report an unstable interval."
        )

    intervals = {
        key: [float(x) for x in np.percentile(values, [2.5, 97.5])]
        for key, values in draws.items()
    }
    result = {
        "analysis": "joint repetition-cluster and multinomial calibration/tomography bootstrap",
        "input_file": str(input_path),
        "backend": report.get("backend"),
        "original_repetitions": len(runs),
        "bootstrap_samples_requested": samples,
        "bootstrap_samples_successful": successful,
        "bootstrap_failures": failures,
        "seed": seed,
        "point_estimate_from_pooled_counts": point,
        "percentile_95pct_confidence_intervals": intervals,
        "bootstrap_means": {key: float(np.mean(values)) for key, values in draws.items()},
        "bootstrap_standard_deviations": {key: float(np.std(values, ddof=1)) for key, values in draws.items()},
        "method_notes": [
            "Each bootstrap replicate resamples whole acquisition repetitions with replacement.",
            "Within each selected pooled batch, tomography outcomes and each prepared-state calibration outcome are independently resampled as multinomials.",
            "Calibration matrices are recomputed inside every replicate and are not held fixed.",
            "Intervals are percentile intervals; they quantify sampling and observed batch variability under the assumed measurement model.",
            "Unmodelled drift within a repetition, gate/model error, and systematic calibration preparation error are not automatically removed."
        ]
    }
    Path(output_path).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "point_estimate": point,
        "95pct_intervals": intervals,
        "successful": successful,
        "failures": len(failures),
        "output": str(output_path)
    }, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="bell_tomography_ibm_kingston.json")
    parser.add_argument("--output", default="bell_tomography_bootstrap.json")
    parser.add_argument("--samples", type=int, default=BOOTSTRAP_SAMPLES)
    parser.add_argument("--seed", type=int, default=BOOTSTRAP_SEED)
    args = parser.parse_args()
    analyze(args.input, args.output, args.samples, args.seed)
