"""Higher-powered, randomized CHSH replication with readout calibration.

Runs 10 repetitions per backend by default. Circuit order is independently shuffled
for each repetition to reduce fixed-order drift. Raw results are primary; readout
linear-inversion results are diagnostic only.
"""

from ibm_quantum_budget import require_reservation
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

SHOTS = int(os.environ.get("IQP_SHOTS", "1024"))
REPEATS = int(os.environ.get("IQP_REPEATS", "10"))
BACKEND_NAME = os.environ.get("IQP_BACKEND", "ibm_fez")
SEED = int(os.environ.get("IQP_ORDER_SEED", "20261118"))
ALICE = {"A0": 0.0, "A1": math.pi / 2}
BOB = {"B0": math.pi / 4, "B1": -math.pi / 4}
SETTINGS = [("A0", "B0"), ("A0", "B1"), ("A1", "B0"), ("A1", "B1")]
SIGNS = [1, 1, 1, -1]
PARITY = np.array([1.0, -1.0, -1.0, 1.0])


def chsh_circuit(a, b):
    qc = QuantumCircuit(2, name=f"chsh_{a}_{b}")
    qc.h(0)
    qc.cx(0, 1)
    qc.ry(-ALICE[a], 0)
    qc.ry(-BOB[b], 1)
    qc.measure_all()
    return qc


def calibration_circuit(state):
    qc = QuantumCircuit(2, name=f"cal_{state}")
    if state & 1:
        qc.x(0)
    if state & 2:
        qc.x(1)
    qc.measure_all()
    return qc


def probabilities(counts):
    total = sum(counts.values())
    if total <= 0:
        raise ValueError("No shots returned for a circuit.")
    p = np.zeros(4, dtype=float)
    for key, count in counts.items():
        bits = key.replace(" ", "")
        if len(bits) != 2 or any(bit not in "01" for bit in bits):
            raise ValueError(f"Unexpected measurement key: {key!r}")
        p[int(bits, 2)] += count / total
    return p, total


def main():
    require_reservation()
    if SHOTS < 100 or REPEATS < 2:
        raise ValueError("IQP_SHOTS must be >=100 and IQP_REPEATS >=2.")
    token, instance = os.getenv("IQP_API_KEY"), os.getenv("IQP_INSTANCE_CRN")
    if not token or not instance:
        raise ValueError("IQP_API_KEY and IQP_INSTANCE_CRN must be configured.")

    service = QiskitRuntimeService(
        channel="ibm_quantum_platform", token=token, instance=instance
    )
    backend = service.backend(BACKEND_NAME)
    status = backend.status()
    print(f"Backend={backend.name}; operational={status.operational}; pending={status.pending_jobs}")
    if not status.operational:
        raise RuntimeError(f"{BACKEND_NAME} is not operational.")

    entries = []
    for a, b in SETTINGS:
        entries.append((f"chsh_{a}_{b}", chsh_circuit(a, b), "chsh", (a, b)))
    for state in range(4):
        entries.append((f"cal_{state}", calibration_circuit(state), "cal", state))

    rng = random.Random(SEED)
    pass_manager = generate_preset_pass_manager(optimization_level=1, backend=backend)
    sampler = SamplerV2(mode=backend)
    runs = []

    for rep in range(1, REPEATS + 1):
        ordered = list(entries)
        rng.shuffle(ordered)
        names = [entry[0] for entry in ordered]
        isa = pass_manager.run([entry[1] for entry in ordered])
        print(f"\n=== {BACKEND_NAME}: repetition {rep}/{REPEATS} ===")
        print("Randomized submission order: " + ", ".join(names))
        job = sampler.run(isa, shots=SHOTS)
        print(f"IBM_JOB_ID: {job.job_id()}")
        result = job.result()
        by_name = {name: result[i].data.meas.get_counts() for i, name in enumerate(names)}

        matrix = np.zeros((4, 4), dtype=float)
        cal_shots = []
        for state in range(4):
            p, n = probabilities(by_name[f"cal_{state}"])
            matrix[:, state] = p
            cal_shots.append(n)
        cond = float(np.linalg.cond(matrix))
        inverse = np.linalg.pinv(matrix) if (not np.isfinite(cond) or cond > 100) else np.linalg.inv(matrix)

        raw_es, mitigated_es, per_setting = [], [], {}
        chsh_shots = 0
        for a, b in SETTINGS:
            counts = by_name[f"chsh_{a}_{b}"]
            p, n = probabilities(counts)
            e = float(PARITY @ p)
            corrected = inverse @ p
            norm = float(corrected.sum())
            if abs(norm) < 1e-12:
                raise ValueError("Readout mitigation returned zero normalization.")
            corrected /= norm
            em = float(PARITY @ corrected)
            raw_es.append(e)
            mitigated_es.append(em)
            chsh_shots += n
            per_setting[f"{a}_{b}"] = {"correlation": e, "mitigated_correlation": em, "shots": n}
        raw_s = float(np.dot(SIGNS, raw_es))
        mitigated_s = float(np.dot(SIGNS, mitigated_es))
        shot_se = math.sqrt(sum(max(0.0, 1.0 - e * e) / SHOTS for e in raw_es))
        run = {
            "repetition": rep, "job_id": job.job_id(), "submission_order": names,
            "raw_correlations": raw_es, "readout_mitigated_correlations": mitigated_es,
            "settings": per_setting, "raw_chsh_s": raw_s, "raw_shot_standard_error": shot_se,
            "readout_mitigated_chsh_s": mitigated_s,
            "readout_calibration_condition_number": cond,
            "chsh_shots": chsh_shots, "calibration_shots": cal_shots,
        }
        runs.append(run)
        print(f"Raw S={raw_s:+.5f} +/- {shot_se:.5f} (within-run shot SE)")
        print(f"Mitigated S={mitigated_s:+.5f} (diagnostic only); calibration cond={cond:.3f}")
        print(f"Shots: CHSH={chsh_shots}, calibration={sum(cal_shots)}")

    raw = [r["raw_chsh_s"] for r in runs]
    corrected = [r["readout_mitigated_chsh_s"] for r in runs]
    report = {
        "backend": BACKEND_NAME, "shots_per_circuit": SHOTS, "repetitions": REPEATS,
        "order_seed": SEED, "created_utc": datetime.now(timezone.utc).isoformat(),
        "backend_operational": bool(status.operational), "classical_bound": 2.0,
        "ideal_quantum_value": 2 * math.sqrt(2),
        "mean_raw_chsh_s": float(np.mean(raw)), "sd_raw_chsh_s_between_runs": float(np.std(raw, ddof=1)),
        "mean_readout_mitigated_chsh_s": float(np.mean(corrected)),
        "mean_within_run_shot_se": float(np.mean([r["raw_shot_standard_error"] for r in runs])),
        "runs": runs,
    }
    path = f"chsh_validation_{BACKEND_NAME}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"REPORT_WRITTEN: {path}")
    print(f"Mean raw S={report['mean_raw_chsh_s']:+.5f}; between-run SD={report['sd_raw_chsh_s_between_runs']:.5f}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
