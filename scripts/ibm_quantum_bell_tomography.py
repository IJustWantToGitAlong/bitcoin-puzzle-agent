"""Nine-setting two-qubit Bell-state tomography on IBM Quantum hardware.

Reconstructs the density matrix by linear inversion from XX, XY, ..., ZZ
measurements. Uses basis- and qubit-specific single-qubit readout calibration.
Raw and readout-corrected estimates are both retained; corrected linear
inversion is diagnostic and is not forced to be physical.
"""
import json
import math
import os
import random
import sys
from datetime import datetime, timezone

import numpy as np
from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from bell_state_mle import reconstruct_mle

BACKEND_NAME = os.getenv("IQP_BACKEND", "ibm_kingston")
SHOTS = int(os.getenv("IQP_SHOTS", "1024"))
REPEATS = int(os.getenv("IQP_REPEATS", "10"))
SEED = int(os.getenv("IQP_ORDER_SEED", "20261118"))
BASES = ("X", "Y", "Z")
PAULI = {
    "I": np.eye(2, dtype=complex),
    "X": np.array([[0, 1], [1, 0]], dtype=complex),
    "Y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "Z": np.array([[1, 0], [0, -1]], dtype=complex),
}
PHI = np.array([1, 0, 0, 1], dtype=complex) / math.sqrt(2)


def rotate_for_measurement(qc, qubit, basis):
    if basis == "X":
        qc.h(qubit)
    elif basis == "Y":
        qc.sdg(qubit)
        qc.h(qubit)


def prepare_eigenstate(qc, qubit, basis, eigenbit):
    if basis == "Z":
        if eigenbit:
            qc.x(qubit)
    elif basis == "X":
        if eigenbit:
            qc.x(qubit)
        qc.h(qubit)
    elif basis == "Y":
        if eigenbit:
            qc.x(qubit)
        qc.h(qubit)
        qc.s(qubit)


def tomography_circuit(b0, b1):
    qc = QuantumCircuit(2, name=f"tom_{b0}{b1}")
    qc.h(0)
    qc.cx(0, 1)
    rotate_for_measurement(qc, 0, b0)
    rotate_for_measurement(qc, 1, b1)
    qc.measure_all()
    return qc


def calibration_circuit(qubit, basis, eigenbit):
    qc = QuantumCircuit(2, name=f"cal_q{qubit}_{basis}_{eigenbit}")
    prepare_eigenstate(qc, qubit, basis, eigenbit)
    rotate_for_measurement(qc, qubit, basis)
    qc.measure_all()
    return qc


def counts_vector(counts):
    v = np.zeros(4, dtype=float)
    n = sum(counts.values())
    if n <= 0:
        raise ValueError("Empty counts.")
    for key, count in counts.items():
        bits = key.replace(" ", "")
        if len(bits) != 2 or any(x not in "01" for x in bits):
            raise ValueError(f"Unexpected measurement key: {key!r}")
        v[int(bits, 2)] += count / n
    return v, n


def local_calibration(counts0, counts1, qubit):
    matrix = np.zeros((2, 2), dtype=float)
    for true_bit, counts in enumerate((counts0, counts1)):
        n = sum(counts.values())
        if n <= 0:
            raise ValueError("Empty calibration counts.")
        for key, count in counts.items():
            bits = key.replace(" ", "")
            observed = int(bits[-1] if qubit == 0 else bits[-2])
            matrix[observed, true_bit] += count / n
    return matrix


def reconstruct(distributions, calibrations, mitigate):
    rho = np.zeros((4, 4), dtype=complex)
    coeff_sums = {}
    coeff_counts = {}
    conditions = []
    for b0 in BASES:
        for b1 in BASES:
            p = distributions[b0 + b1].copy()
            if mitigate:
                a0, a1 = calibrations[(0, b0)], calibrations[(1, b1)]
                response = np.kron(a1, a0)  # bitstring order is q1 q0
                conditions.extend([np.linalg.cond(a0), np.linalg.cond(a1)])
                p = np.linalg.pinv(response) @ p
                total = p.sum()
                if abs(total) < 1e-10:
                    raise ValueError("Readout correction has near-zero normalization.")
                p = p / total
            z0 = sum(p[i] * (1 if (i & 1) == 0 else -1) for i in range(4))
            z1 = sum(p[i] * (1 if (i & 2) == 0 else -1) for i in range(4))
            zz = sum(p[i] * (1 if ((i & 1) == (i >> 1 & 1)) else -1) for i in range(4))
            for key, value in (("I" + b1, z1), (b0 + "I", z0), (b0 + b1, zz)):
                coeff_sums[key] = coeff_sums.get(key, 0.0) + value
                coeff_counts[key] = coeff_counts.get(key, 0) + 1
    coeffs = {key: value / coeff_counts[key] for key, value in coeff_sums.items()}
    rho = 0.25 * np.kron(PAULI["I"], PAULI["I"])
    for key, value in coeffs.items():
        rho += 0.25 * value * np.kron(PAULI[key[1]], PAULI[key[0]])
    rho = (rho + rho.conj().T) / 2
    fidelity = float(np.real(np.vdot(PHI, rho @ PHI)))
    eig = np.linalg.eigvalsh(rho)
    purity = float(np.real(np.trace(rho @ rho)))
    return {
        "rho_real": np.real(rho).tolist(),
        "rho_imag": np.imag(rho).tolist(),
        "bell_phi_plus_fidelity": fidelity,
        "purity": purity,
        "minimum_density_eigenvalue": float(eig.min()),
        "trace": float(np.real(np.trace(rho))),
        "calibration_condition_max": float(max(conditions)) if conditions else None,
    }


def main():
    if SHOTS < 100 or REPEATS < 2:
        raise ValueError("Use at least 100 shots and 2 repetitions.")
    token, instance = os.getenv("IQP_API_KEY"), os.getenv("IQP_INSTANCE_CRN")
    if not token or not instance:
        raise ValueError("IQP_API_KEY and IQP_INSTANCE_CRN secrets are required.")
    service = QiskitRuntimeService(channel="ibm_quantum_platform", token=token, instance=instance)
    backend = service.backend(BACKEND_NAME)
    status = backend.status()
    print(f"Backend={backend.name}; operational={status.operational}; pending={status.pending_jobs}")
    if not status.operational:
        raise RuntimeError(f"{BACKEND_NAME} is not operational.")

    entries = []
    for b0 in BASES:
        for b1 in BASES:
            name = f"tom_{b0}{b1}"
            entries.append((name, tomography_circuit(b0, b1), "tom", b0 + b1))
    for q in (0, 1):
        for basis in BASES:
            for bit in (0, 1):
                name = f"cal_q{q}_{basis}_{bit}"
                entries.append((name, calibration_circuit(q, basis, bit), "cal", (q, basis, bit)))

    rng = random.Random(SEED)
    pass_manager = generate_preset_pass_manager(optimization_level=1, backend=backend)
    sampler = SamplerV2(mode=backend)
    runs = []
    for rep in range(1, REPEATS + 1):
        ordered = list(entries)
        rng.shuffle(ordered)
        names = [e[0] for e in ordered]
        isa = pass_manager.run([e[1] for e in ordered])
        print(f"\n=== {BACKEND_NAME} tomography repetition {rep}/{REPEATS} ===")
        print("Randomized submission order: " + ", ".join(names))
        job = sampler.run(isa, shots=SHOTS)
        print("IBM_JOB_ID: " + job.job_id())
        result = job.result()
        counts_by_name = {name: result[i].data.meas.get_counts() for i, name in enumerate(names)}

        distributions, total_tom = {}, 0
        for b0 in BASES:
            for b1 in BASES:
                p, n = counts_vector(counts_by_name[f"tom_{b0}{b1}"])
                distributions[b0 + b1] = p
                total_tom += n
        calibrations = {}
        total_cal = 0
        for q in (0, 1):
            for basis in BASES:
                c0 = counts_by_name[f"cal_q{q}_{basis}_0"]
                c1 = counts_by_name[f"cal_q{q}_{basis}_1"]
                total_cal += sum(c0.values()) + sum(c1.values())
                calibrations[(q, basis)] = local_calibration(c0, c1, q)
        raw = reconstruct(distributions, calibrations, False)
        corrected = reconstruct(distributions, calibrations, True)
        mle = reconstruct_mle(distributions, calibrations)
        # Preserve raw multinomial counts so a later bootstrap can resample
        # tomography and calibration uncertainty jointly. Bitstring index is
        # q1q0, matching the tensor-product response convention above.
        tomography_counts = {
            b0 + b1: [int(counts_by_name[f"tom_{b0}{b1}"].get(format(i, "02b"), 0))
                      for i in range(4)]
            for b0 in BASES for b1 in BASES
        }
        calibration_counts = {}
        for q in (0, 1):
            for basis in BASES:
                for true_bit in (0, 1):
                    counts = counts_by_name[f"cal_q{q}_{basis}_{true_bit}"]
                    observed = [0, 0]
                    for bitstring, count in counts.items():
                        bits = bitstring.replace(" ", "")
                        measured_bit = int(bits[-1] if q == 0 else bits[-2])
                        observed[measured_bit] += int(count)
                    calibration_counts[f"q{q}_{basis}_{true_bit}"] = observed

        runs.append({
            "repetition": rep, "job_id": job.job_id(),
            "raw": raw, "readout_corrected": corrected, "maximum_likelihood": mle,
            "tomography_counts_q1q0": tomography_counts,
            "calibration_counts_observed0_1": calibration_counts,
            "tomography_shots": total_tom, "calibration_shots": total_cal,
        })
        print(f"Raw Bell fidelity={raw['bell_phi_plus_fidelity']:.5f}; "
              f"readout-corrected={corrected['bell_phi_plus_fidelity']:.5f}")
        print(f"Purity(raw)={raw['purity']:.5f}; min eigenvalue(raw)="
              f"{raw['minimum_density_eigenvalue']:.5f}; "
              f"calibration max condition={corrected['calibration_condition_max']:.3f}")
        print(f"Shots: tomography={total_tom}; calibration={total_cal}")

    raw_f = [r["raw"]["bell_phi_plus_fidelity"] for r in runs]
    corr_f = [r["readout_corrected"]["bell_phi_plus_fidelity"] for r in runs]
    mle_f = [r["maximum_likelihood"]["bell_phi_plus_fidelity"] for r in runs]
    raw_sd = float(np.std(raw_f, ddof=1))
    corr_sd = float(np.std(corr_f, ddof=1))
    mle_sd = float(np.std(mle_f, ddof=1))
    t_critical_95 = {5: 2.776445, 10: 2.262157}[REPEATS]
    raw_half_width = t_critical_95 * raw_sd / math.sqrt(REPEATS)
    corr_half_width = t_critical_95 * corr_sd / math.sqrt(REPEATS)
    mle_half_width = t_critical_95 * mle_sd / math.sqrt(REPEATS)
    report = {
        "backend": BACKEND_NAME, "shots_per_circuit": SHOTS, "repetitions": REPEATS,
        "order_seed": SEED, "created_utc": datetime.now(timezone.utc).isoformat(),
        "backend_operational": bool(status.operational),
        "measurement_bases": [a + b for a in BASES for b in BASES],
        "circuits_per_repetition": len(entries),
        "total_shots": sum(r["tomography_shots"] + r["calibration_shots"] for r in runs),
        "mean_raw_fidelity": float(np.mean(raw_f)),
        "sd_raw_fidelity_between_repetitions": raw_sd,
        "raw_fidelity_95pct_t_confidence_interval": [
            float(np.mean(raw_f) - raw_half_width), float(np.mean(raw_f) + raw_half_width)
        ],
        "mean_readout_corrected_fidelity": float(np.mean(corr_f)),
        "readout_corrected_fidelity_95pct_t_confidence_interval": [
            float(np.mean(corr_f) - corr_half_width), float(np.mean(corr_f) + corr_half_width)
        ],
        "mean_mle_fidelity": float(np.mean(mle_f)),
        "sd_mle_fidelity_between_repetitions": mle_sd,
        "mle_fidelity_95pct_t_confidence_interval": [
            float(np.mean(mle_f) - mle_half_width), float(np.mean(mle_f) + mle_half_width)
        ],
        "all_mle_optimizers_converged": all(r["maximum_likelihood"]["converged"] for r in runs),
        "runs": runs,
        "interpretation_note": "MLE estimates are constrained to physical density matrices. Raw multinomial tomography and calibration counts are retained for joint cluster/multinomial bootstrap analysis. Linear-inversion estimates may be nonphysical and corrected values are diagnostic.",
    }
    path = f"bell_tomography_{BACKEND_NAME}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"REPORT_WRITTEN: {path}")
    print(f"Mean raw fidelity={report['mean_raw_fidelity']:.5f}; "
          f"95% t CI=[{report['raw_fidelity_95pct_t_confidence_interval'][0]:.5f}, "
          f"{report['raw_fidelity_95pct_t_confidence_interval'][1]:.5f}]")
    print(f"Mean readout-corrected fidelity={report['mean_readout_corrected_fidelity']:.5f} "
          f"(diagnostic; 95% t CI in JSON report)")
    print("Mean physical MLE fidelity={:.5f}; 95% t CI={}; all optimizers converged={}".format(
        report["mean_mle_fidelity"], report["mle_fidelity_95pct_t_confidence_interval"],
        report["all_mle_optimizers_converged"]))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
