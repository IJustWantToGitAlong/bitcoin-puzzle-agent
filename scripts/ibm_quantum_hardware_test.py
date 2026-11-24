"""Submit a tiny, real hardware sampling job to IBM Quantum.

This is deliberately opt-in via workflow_dispatch and capped at 128 shots.
It never prints credentials.
"""

from ibm_quantum_budget import require_reservation
import os
import sys

from qiskit import QuantumCircuit
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2


def main() -> int:
    require_reservation()
    api_key = os.environ.get("IQP_API_KEY", "").strip()
    instance = os.environ.get("IQP_INSTANCE_CRN", "").strip()
    backend_name = os.environ.get("IQP_BACKEND", "ibm_fez").strip()
    shots = 128

    if not api_key or not instance:
        print("FAIL: Missing IQP_API_KEY or IQP_INSTANCE_CRN GitHub secret.")
        return 1

    print("Connecting to IBM Quantum Platform...")
    try:
        service = QiskitRuntimeService(
            channel="ibm_quantum_platform",
            token=api_key,
            instance=instance,
        )
        backend = service.backend(backend_name)
        status = backend.status()
    except Exception as exc:
        print(f"FAIL: Could not load backend {backend_name}: {type(exc).__name__}: {exc}")
        return 1

    print(f"Backend: {backend.name}")
    print(f"Operational: {status.operational}")
    print(f"Pending jobs: {status.pending_jobs}")
    if not status.operational:
        print("FAIL: Selected backend is not operational. No job was submitted.")
        return 1

    # One qubit in |0>, Hadamard to create an equal superposition, then measure.
    circuit = QuantumCircuit(1)
    circuit.h(0)
    circuit.measure_all()
    print("Circuit: 1 qubit, H gate, measurement")
    print(f"Shots: {shots}")

    try:
        pass_manager = generate_preset_pass_manager(
            optimization_level=1,
            backend=backend,
        )
        isa_circuit = pass_manager.run(circuit)
        sampler = SamplerV2(mode=backend)
        job = sampler.run([isa_circuit], shots=shots)
        print(f"SUBMITTED: IBM job ID {job.job_id()}")
        print("Waiting for hardware result...")
        result = job.result()
        counts = result[0].data.meas.get_counts()
    except Exception as exc:
        print(f"FAIL: Quantum job did not complete: {type(exc).__name__}: {exc}")
        return 1

    total = sum(counts.values())
    if total != shots:
        print(f"FAIL: Expected {shots} shots, received {total}. Counts: {counts}")
        return 1

    print("\nREAL HARDWARE RESULT")
    print(f"Backend: {backend.name}")
    print(f"Job ID: {job.job_id()}")
    print(f"Shots returned: {total}")
    for bitstring, count in sorted(counts.items()):
        print(f"  {bitstring}: {count} ({count / total:.1%})")
    print("\nSUCCESS: IBM hardware returned measurement results.")
    print("Note: a 50/50 split is the ideal expectation; real hardware can vary.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
