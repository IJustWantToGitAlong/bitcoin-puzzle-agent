"""Run a CHSH Bell-inequality experiment on IBM Quantum hardware.

The circuit prepares |Phi+> and measures four pairs of local settings.
For each setting, Ry(-angle) rotates the requested X-Z observable onto Z.
"""

from ibm_quantum_budget import require_reservation

import math
import os
import sys

from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

SHOTS_PER_SETTING = 512

# Observable direction n(angle) = sin(angle) X + cos(angle) Z.
ALICE = {"A0": 0.0, "A1": math.pi / 2}
BOB = {"B0": math.pi / 4, "B1": -math.pi / 4}
SETTINGS = [
    ("A0", "B0", +1),
    ("A0", "B1", +1),
    ("A1", "B0", +1),
    ("A1", "B1", -1),
]


def make_circuit(alice_angle: float, bob_angle: float, name: str) -> QuantumCircuit:
    circuit = QuantumCircuit(2, name=name)
    # Prepare the maximally entangled Bell state (|00> + |11>) / sqrt(2).
    circuit.h(0)
    circuit.cx(0, 1)
    # Rotate each local measurement axis onto the computational Z basis.
    circuit.ry(-alice_angle, 0)
    circuit.ry(-bob_angle, 1)
    circuit.measure_all()
    return circuit


def parity_correlation(counts: dict) -> tuple[float, int]:
    total = sum(counts.values())
    if total == 0:
        raise ValueError("No measurement shots were returned.")
    # Equal bits have eigenvalue product +1; unequal bits have -1.
    same = 0
    different = 0
    for bitstring, count in counts.items():
        bits = bitstring.replace(" ", "")
        if len(bits) != 2 or any(bit not in "01" for bit in bits):
            raise ValueError(f"Unexpected two-qubit result key: {bitstring!r}")
        if bits[0] == bits[1]:
            same += count
        else:
            different += count
    return (same - different) / total, total


def main() -> int:
    require_reservation()
    api_key = os.environ.get("IQP_API_KEY")
    instance = os.environ.get("IQP_INSTANCE_CRN")
    backend_name = os.environ.get("IQP_BACKEND", "ibm_fez")
    if not api_key or not instance:
        print("ERROR: IQP_API_KEY and IQP_INSTANCE_CRN must be configured.")
        return 2

    print("Connecting to IBM Quantum...")
    service = QiskitRuntimeService(
        channel="ibm_quantum_platform",
        token=api_key,
        instance=instance,
    )
    backend = service.backend(backend_name)
    status = backend.status()
    print(f"Backend: {backend.name}")
    print(f"Operational: {status.operational}")
    print(f"Pending jobs: {status.pending_jobs}")
    if not status.operational:
        print(f"ERROR: Backend {backend_name} is not operational.")
        return 1

    circuits = []
    for alice_name, bob_name, _ in SETTINGS:
        circuits.append(
            make_circuit(
                ALICE[alice_name],
                BOB[bob_name],
                f"{alice_name}_{bob_name}",
            )
        )

    print(f"Preparing {len(circuits)} measurement settings.")
    print(f"Shots per setting: {SHOTS_PER_SETTING}")
    pass_manager = generate_preset_pass_manager(
        optimization_level=1,
        backend=backend,
    )
    isa_circuits = pass_manager.run(circuits)

    sampler = SamplerV2(mode=backend)
    job = sampler.run(isa_circuits, shots=SHOTS_PER_SETTING)
    print(f"SUBMITTED: IBM job ID {job.job_id()}")
    print("Waiting for hardware results...")
    result = job.result()

    correlations = {}
    total_shots = 0
    for index, (alice_name, bob_name, _) in enumerate(SETTINGS):
        counts = result[index].data.meas.get_counts()
        correlation, shots = parity_correlation(counts)
        correlations[(alice_name, bob_name)] = correlation
        total_shots += shots
        print(
            f"{alice_name}/{bob_name}: E = {correlation:+.4f}; "
            f"{shots} shots; counts = {counts}"
        )

    # CHSH S = E(A0,B0) + E(A0,B1) + E(A1,B0) - E(A1,B1).
    terms = [
        (("A0", "B0"), +1),
        (("A0", "B1"), +1),
        (("A1", "B0"), +1),
        (("A1", "B1"), -1),
    ]
    s_value = sum(sign * correlations[key] for key, sign in terms)

    # Independent-shot standard error propagated across the four correlations.
    variance = 0.0
    for key, _ in terms:
        e = correlations[key]
        variance += max(0.0, 1.0 - e * e) / SHOTS_PER_SETTING
    standard_error = math.sqrt(variance)
    sigma_above_classical = (
        (s_value - 2.0) / standard_error if standard_error > 0 else float("inf")
    )

    print("\nCHSH SUMMARY")
    print(f"Total hardware shots: {total_shots}")
    print(f"S = {s_value:.4f} +/- {standard_error:.4f} (one standard error)")
    print("Classical local-realistic bound: |S| <= 2")
    print(f"Ideal quantum prediction: 2*sqrt(2) = {2 * math.sqrt(2):.4f}")
    print(f"Distance above +2 bound: {sigma_above_classical:.2f} standard errors")

    if abs(s_value) > 2.0:
        print("OBSERVED: CHSH value is above the classical bound in magnitude.")
        print("Assess statistical uncertainty and experimental assumptions before drawing conclusions.")
    else:
        print("OBSERVED: This run did not exceed the classical CHSH bound.")
        print("Noise, calibration, and finite sampling can reduce the measured value.")

    print("SUCCESS: IBM hardware returned all four CHSH measurement datasets.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
