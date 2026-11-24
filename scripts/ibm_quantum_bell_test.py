"""Run a two-qubit Bell-state experiment on IBM Quantum hardware."""

from ibm_quantum_budget import require_reservation

import os
import sys
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

SHOTS = 256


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

    # Prepare |Phi+> = (|00> + |11>) / sqrt(2), then measure both qubits.
    circuit = QuantumCircuit(2)
    circuit.h(0)
    circuit.cx(0, 1)
    circuit.measure_all()

    print("\nBell-state circuit:")
    print(circuit.draw(output="text"))
    print(f"Shots: {SHOTS}")

    pass_manager = generate_preset_pass_manager(
        optimization_level=1,
        backend=backend,
    )
    isa_circuit = pass_manager.run(circuit)

    sampler = SamplerV2(mode=backend)
    job = sampler.run([isa_circuit], shots=SHOTS)
    print(f"SUBMITTED: IBM job ID {job.job_id()}")
    print("Waiting for hardware results...")

    result = job.result()
    counts = result[0].data.meas.get_counts()
    total = sum(counts.values())
    if total != SHOTS:
        print(f"ERROR: Expected {SHOTS} shots, received {total}.")
        print(f"Counts: {counts}")
        return 1

    # Normalize keys in case a provider formats bitstrings with spaces.
    normalized = {}
    for bitstring, count in counts.items():
        key = bitstring.replace(" ", "")
        normalized[key] = normalized.get(key, 0) + count

    same = normalized.get("00", 0) + normalized.get("11", 0)
    different = normalized.get("01", 0) + normalized.get("10", 0)
    correlation = same / total * 100

    print("\nRESULTS")
    for bitstring, count in sorted(normalized.items()):
        print(f"  {bitstring}: {count} ({count / total:.1%})")
    print(f"Shots returned: {total}")
    print(f"Same-bit outcomes (00 or 11): {same} ({correlation:.1f}%)")
    print(f"Different-bit outcomes (01 or 10): {different} ({different / total:.1%})")
    print("\nIdeal Bell-state behavior: outcomes 00 and 11, approximately 50% each.")
    print("SUCCESS: IBM hardware returned Bell-state measurement results.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
