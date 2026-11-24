"""Repeat CHSH experiments across IBM backends with readout calibration.

Each repetition submits four CHSH setting circuits plus four computational-basis
readout-calibration circuits. Calibration uses linear inversion of the measured
two-qubit assignment matrix. Raw CHSH statistics remain the primary result.
"""

from ibm_quantum_budget import require_reservation

import json
import math
import os
import sys
from datetime import datetime, timezone

import numpy as np
from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

SHOTS = int(os.environ.get("IQP_SHOTS", "512"))
REPEATS = int(os.environ.get("IQP_REPEATS", "2"))
BACKEND_NAME = os.environ.get("IQP_BACKEND", "ibm_fez")

ALICE_ANGLES = {"A0": 0.0, "A1": math.pi / 2}
BOB_ANGLES = {"B0": math.pi / 4, "B1": -math.pi / 4}
SETTING_PAIRS = [("A0", "B0"), ("A0", "B1"), ("A1", "B0"), ("A1", "B1")]
CHSH_SIGNS = [1, 1, 1, -1]
PARITY = np.array([1.0, -1.0, -1.0, 1.0])


def make_chsh_circuit(alice_angle, bob_angle, name):
    qc = QuantumCircuit(2, name=name)
    qc.h(0)
    qc.cx(0, 1)
    # Rotate the requested X-Z observable onto the measured Z axis.
    qc.ry(-alice_angle, 0)
    qc.ry(-bob_angle, 1)
    qc.measure_all()
    return qc


def make_calibration_circuit(prepared_state):
    qc = QuantumCircuit(2, name=f"readout_cal_{prepared_state:02b}")
    # Count-string order is q1q0: integer bit 0 is q0, bit 1 is q1.
    if prepared_state & 1:
        qc.x(0)
    if prepared_state & 2:
        qc.x(1)
    qc.measure_all()
    return qc


def counts_to_probabilities(counts):
    total = sum(counts.values())
    if total <= 0:
        raise ValueError("A circuit returned no measurement shots.")
    probabilities = np.zeros(4, dtype=float)
    for bitstring, count in counts.items():
        bits = bitstring.replace(" ", "")
        if len(bits) != 2 or any(bit not in "01" for bit in bits):
            raise ValueError(f"Unexpected two-qubit result key: {bitstring!r}")
        probabilities[int(bits, 2)] += count / total
    return probabilities, total


def correlation_from_counts(counts):
    probabilities, shots = counts_to_probabilities(counts)
    return float(PARITY @ probabilities), shots, probabilities


def main():
    require_reservation()
    if SHOTS < 100 or REPEATS < 1:
        print("ERROR: IQP_SHOTS must be >=100 and IQP_REPEATS must be >=1.")
        return 2
    api_key = os.environ.get("IQP_API_KEY")
    instance = os.environ.get("IQP_INSTANCE_CRN")
    if not api_key or not instance:
        print("ERROR: IQP_API_KEY and IQP_INSTANCE_CRN must be configured.")
        return 2

    print(f"Connecting to IBM Quantum backend {BACKEND_NAME}...")
    service = QiskitRuntimeService(
        channel="ibm_quantum_platform", token=api_key, instance=instance
    )
    backend = service.backend(BACKEND_NAME)
    status = backend.status()
    print(f"Backend: {backend.name}; operational: {status.operational}; pending: {status.pending_jobs}")
    if not status.operational:
        print(f"ERROR: Backend {BACKEND_NAME} is not operational.")
        return 1

    base_circuits = [
        make_chsh_circuit(ALICE_ANGLES[a], BOB_ANGLES[b], f"{a}_{b}")
        for a, b in SETTING_PAIRS
    ]
    calibration_circuits = [make_calibration_circuit(i) for i in range(4)]
    all_circuits = base_circuits + calibration_circuits
    pass_manager = generate_preset_pass_manager(optimization_level=1, backend=backend)
    isa_circuits = pass_manager.run(all_circuits)
    sampler = SamplerV2(mode=backend)

    reports = []
    for repetition in range(1, REPEATS + 1):
        print(f"\n=== Repetition {repetition}/{REPEATS} on {BACKEND_NAME} ===")
        job = sampler.run(isa_circuits, shots=SHOTS)
        print(f"SUBMITTED: IBM job ID {job.job_id()}")
        result = job.result()

        calibration = np.zeros((4, 4), dtype=float)
        calibration_shots = []
        for prepared in range(4):
            counts = result[4 + prepared].data.meas.get_counts()
            probabilities, n = counts_to_probabilities(counts)
            calibration[:, prepared] = probabilities
            calibration_shots.append(n)

        condition_number = float(np.linalg.cond(calibration))
        if not np.isfinite(condition_number) or condition_number > 100:
            print(
                "WARNING: Readout calibration matrix is ill-conditioned "
                f"(condition number {condition_number:.2f}); mitigated values may be unstable."
            )
            inverse = np.linalg.pinv(calibration)
        else:
            inverse = np.linalg.inv(calibration)

        raw_correlations = []
        mitigated_correlations = []
        raw_terms = []
        total_chsh_shots = 0

        for index, (alice, bob) in enumerate(SETTING_PAIRS):
            counts = result[index].data.meas.get_counts()
            raw_e, n, observed = correlation_from_counts(counts)
            corrected = inverse @ observed
            corrected_total = float(np.sum(corrected))
            if abs(corrected_total) < 1e-12:
                raise ValueError("Readout mitigation produced a zero-normalization distribution.")
            corrected = corrected / corrected_total
            mitigated_e = float(PARITY @ corrected)
            raw_correlations.append(raw_e)
            mitigated_correlations.append(mitigated_e)
            total_chsh_shots += n
            print(
                f"{alice}/{bob}: raw E={raw_e:+.4f}; "
                f"readout-mitigated E={mitigated_e:+.4f}; shots={n}; counts={counts}"
            )

        raw_s = float(np.dot(CHSH_SIGNS, raw_correlations))
        mitigated_s = float(np.dot(CHSH_SIGNS, mitigated_correlations))
        raw_variance = sum(
            max(0.0, 1.0 - e * e) / SHOTS for e in raw_correlations
        )
        raw_se = math.sqrt(raw_variance)
        sigma_above_two = (abs(raw_s) - 2.0) / raw_se if raw_se > 0 else None

        print(f"Raw CHSH S = {raw_s:+.4f} +/- {raw_se:.4f} (one standard error)")
        print(f"Readout-mitigated CHSH S = {mitigated_s:+.4f} (exploratory)")
        print(f"Raw distance above |S|=2: {sigma_above_two:.2f} standard errors")
        print(f"Readout assignment matrix condition number: {condition_number:.3f}")
        print(f"CHSH shots: {total_chsh_shots}; calibration shots: {sum(calibration_shots)}")

        reports.append({
            "repetition": repetition,
            "job_id": job.job_id(),
            "raw_correlations": raw_correlations,
            "readout_mitigated_correlations": mitigated_correlations,
            "raw_chsh_s": raw_s,
            "raw_standard_error": raw_se,
            "sigma_above_classical_bound": sigma_above_two,
            "readout_mitigated_chsh_s": mitigated_s,
            "readout_calibration_condition_number": condition_number,
            "chsh_shots": total_chsh_shots,
            "calibration_shots": calibration_shots,
        })

    raw_values = [r["raw_chsh_s"] for r in reports]
    mitigated_values = [r["readout_mitigated_chsh_s"] for r in reports]
    print("\n=== BACKEND SUMMARY ===")
    print(f"Backend: {BACKEND_NAME}")
    print(f"Raw S values: {[round(x, 4) for x in raw_values]}")
    print(f"Mean raw S: {float(np.mean(raw_values)):+.4f}")
    print(f"Mean readout-mitigated S: {float(np.mean(mitigated_values)):+.4f}")
    print(f"Classical bound: |S| <= 2; ideal quantum value: {2 * math.sqrt(2):.4f}")
    print("Mitigated results are diagnostic; linear inversion can amplify statistical noise.")

    report = {
        "backend": BACKEND_NAME,
        "shots_per_circuit": SHOTS,
        "repetitions": REPEATS,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "classical_bound": 2.0,
        "ideal_quantum_value": 2 * math.sqrt(2),
        "mean_raw_chsh_s": float(np.mean(raw_values)),
        "mean_readout_mitigated_chsh_s": float(np.mean(mitigated_values)),
        "runs": reports,
    }
    output_path = f"chsh_report_{BACKEND_NAME}.json"
    with open(output_path, "w", encoding="utf-8") as output:
        json.dump(report, output, indent=2)
    print(f"REPORT_WRITTEN: {output_path}")
    print("SUCCESS: Repeated CHSH and readout-calibration data collected from IBM hardware.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
