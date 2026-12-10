#!/usr/bin/env python3
"""Build and optionally submit a fixed toy F17 elliptic-curve oracle test.

The oracle is the repository's existing classically precomputed reversible
lookup oracle. This is not a complete ECDLP/Shor circuit and is not a Bitcoin
attack. Submission is opt-in and hard-pinned to IonQ's simulator.
"""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from qiskit import QuantumCircuit, transpile
from qiskit.providers.basic_provider import BasicSimulator
from toy_elliptic_curve_oracle import (
    ANCILLA_WIRES,
    OUTPUT_WIRES,
    TOTAL_QUBITS,
    U_WIRES,
    V_WIRES,
    build_oracle,
)


def build_test_circuit() -> QuantumCircuit:
    """Evaluate f(1,1)=(1+3*1)P=4P into a clean 3-bit XOR output."""
    qc = QuantumCircuit(TOTAL_QUBITS, 3, name="f17_ec_subgroup_oracle_u1_v1")
    qc.x(U_WIRES[0])  # u = 001
    qc.x(V_WIRES[0])  # v = 001
    for gate in build_oracle():
        if gate[0] == "x":
            qc.x(gate[1])
        elif gate[0] == "cx":
            qc.cx(gate[1], gate[2])
        elif gate[0] == "ccx":
            qc.ccx(gate[1], gate[2], gate[3])
        else:
            raise ValueError(f"unsupported oracle gate: {gate[0]!r}")
    for bit, wire in enumerate(OUTPUT_WIRES):
        qc.measure(wire, bit)
    return qc


def operation_counts(circuit: QuantumCircuit) -> dict:
    counts = Counter(item.operation.name for item in circuit.data)
    two_qubit = sum(
        1 for item in circuit.data if item.operation.num_qubits == 2
    )
    return {
        "operation_counts": dict(sorted(counts.items())),
        "total_operations": len(circuit.data),
        "two_qubit_operations": two_qubit,
        "qubits": circuit.num_qubits,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path("reports/ionq_f17_oracle_benchmark.json"))
    parser.add_argument(
        "--submit-ionq-simulator", action="store_true",
        help="explicitly submit the fixed test circuit to ionq_simulator (never a QPU)",
    )
    parser.add_argument("--shots", type=int, default=512)
    args = parser.parse_args()
    if not 1 <= args.shots <= 10000:
        parser.error("--shots must be between 1 and 10000")

    oracle_gates = build_oracle()
    circuit = build_test_circuit()
    local_simulator = BasicSimulator()
    local_result = local_simulator.run(circuit, shots=args.shots).result()
    local_counts = local_result.get_counts()
    report = {
        "schema_version": "1.0.0",
        "experiment": "F17 toy elliptic-curve subgroup lookup-oracle basis test",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "curve": "y^2 = x^3 + x + 4 (mod 17)",
        "generator": [4, 2],
        "public_point": [16, 6],
        "known_relation": "Q=3P; test f(1,1)=(1+3)P=4P",
        "expected_output_register_integer": 4,
        "expected_qiskit_classical_bitstring": "100",
        "shots": args.shots,
        "logical_circuit": operation_counts(circuit),
        "oracle_gate_list": {
            "x": sum(g[0] == "x" for g in oracle_gates),
            "cx": sum(g[0] == "cx" for g in oracle_gates),
            "ccx": sum(g[0] == "ccx" for g in oracle_gates),
            "total": len(oracle_gates),
            "standard_ccx_decomposition_cx_equivalent": 6 * sum(
                g[0] == "ccx" for g in build_oracle()
            ),
        },
        "local_simulation": {
            "backend": "qiskit_basic_simulator",
            "shots": args.shots,
            "counts": local_counts,
            "expected_counts": {"100": args.shots},
            "passed": local_counts == {"100": args.shots},
        },
        "execution": {
            "submitted": False,
            "backend": None,
            "physical": False,
            "job_id": None,
            "status": "not_submitted",
            "counts": None,
            "transpiled_circuit": None,
        },
        "limitations": [
            "The F17 function is a classically precomputed reversible lookup; it is not arithmetic point addition or scalar multiplication.",
            "The known relation Q=3P is built into the lookup; this circuit does not discover a discrete logarithm.",
            "This is a single basis-state oracle test, not a complete Shor algorithm: no superposition preparation, QFT, or classical post-processing.",
            "F17 and subgroup order 7 are pedagogical only and do not estimate secp256k1 resources.",
            "A physical QPU comparison would measure hardware noise and output error for this toy oracle only; it would not demonstrate cryptanalytic capability.",
        ],
    }

    if not report["local_simulation"]["passed"]:
        raise SystemExit(f"offline simulator produced unexpected output: {local_counts!r}")

    if args.submit_ionq_simulator:
        if not os.environ.get("IONQ_API_KEY"):
            parser.error("IONQ_API_KEY is required for simulator submission; never place it in source or reports")
        from qiskit_ionq import IonQProvider

        provider = IonQProvider()
        backend = provider.get_backend("ionq_simulator")  # fixed; no QPU fallback
        compiled = transpile(circuit, backend=backend, optimization_level=1)
        job = backend.run(compiled, shots=args.shots)
        result = job.result()
        counts = result.get_counts()
        report["execution"] = {
            "submitted": True,
            "backend": "ionq_simulator",
            "physical": False,
            "job_id": job.job_id(),
            "status": str(job.status()),
            "counts": counts,
            "transpiled_circuit": operation_counts(compiled),
        }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if args.submit_ionq_simulator and report["execution"]["status"] not in ("JobStatus.DONE", "DONE"):
        raise SystemExit("IonQ simulator job did not report DONE")
    if args.submit_ionq_simulator:
        counts = report["execution"]["counts"]
        if counts != {"100": args.shots}:
            raise SystemExit(f"unexpected ideal simulator output: {counts!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
