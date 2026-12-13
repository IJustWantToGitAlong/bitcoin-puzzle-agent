#!/usr/bin/env python3
"""Run a bounded F17 elliptic-curve predicate benchmark on IonQ's simulator only.

This is a coherent test of the reversible order-two-point predicate for
E: y^2 = x^3 + x + 4 over F17. It is not secp256k1, Shor's algorithm, or a
Bitcoin Puzzle #71 attack. The backend is deliberately fixed to ionq_simulator.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import qiskit
import qiskit_ionq
from qiskit import QuantumCircuit, transpile
from qiskit_ionq import IonQProvider

try:
    from scripts.reversible_f17_order_two_doubling import build_order_two_doubling
except ModuleNotFoundError:
    from reversible_f17_order_two_doubling import build_order_two_doubling


def build_benchmark_circuit() -> QuantumCircuit:
    """Prepare a superposition of two valid F17 points and evaluate the predicate.

    The two inputs are P=(0,2) and T=(3,0), both on E. T is the unique
    order-two point. The predicate toggles an output flag iff the input is T.
    Input coordinates are uncomputed after the oracle, leaving the control
    qubit entangled with the predicate output.
    """
    logical = build_order_two_doubling()
    qc = QuantumCircuit(logical.qubit_count, 2, name="f17_order_two_predicate")

    # Base point P=(0,2): x=0; y=2 (binary 00010), so y-register bit 1 is wire 6.
    qc.x(6)

    # Use output-x bit 0 (wire 10) as a temporary coherent control.
    control = 10
    qc.h(control)
    # Toggle coordinate bits so control=1 selects T=(3,0), control=0 stays P=(0,2).
    for wire in (0, 1, 6):
        qc.cx(control, wire)

    # Exact reversible predicate: toggle output infinity iff coordinates are (3,0).
    for gate in logical.gates:
        if gate[0] == "X":
            qc.x(gate[1])
        elif gate[0] == "CX":
            qc.cx(gate[1], gate[2])
        elif gate[0] == "CCX":
            qc.ccx(gate[1], gate[2], gate[3])
        else:
            raise ValueError(f"Unsupported logical gate: {gate[0]}")

    # Restore the coordinate register. The control/output correlation remains.
    for wire in (0, 1, 6):
        qc.cx(control, wire)

    # Classical display order is c1c0: expected outcomes are only 00 and 11.
    qc.measure(control, 0)
    qc.measure(20, 1)
    return qc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shots", type=int, default=2048)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/ionq_f17_order_two_benchmark.json"),
    )
    args = parser.parse_args()
    if not 1 <= args.shots <= 10000:
        parser.error("--shots must be between 1 and 10000")
    if not os.environ.get("IONQ_API_KEY"):
        parser.error("Set IONQ_API_KEY in this PowerShell session; never commit it")

    # Fail closed: this benchmark cannot select a QPU or paid hardware target.
    provider = IonQProvider()
    backend = provider.get_backend("ionq_simulator")
    circuit = build_benchmark_circuit()
    compiled = transpile(circuit, backend=backend, optimization_level=1)

    op_counts = Counter({str(k): int(v) for k, v in compiled.count_ops().items()})
    entangling_count = sum(
        int(count)
        for operation, count in compiled.count_ops().items()
        if compiled.find_bit(compiled.data[0].qubits[0]).index >= 0
        and compiled.data[0].operation.num_qubits >= 1
        for _ in ()
    )
    # Count compiled multi-qubit operations directly, independent of gate names.
    multi_qubit_ops = Counter()
    two_qubit_ops = Counter()
    for item in compiled.data:
        n = item.operation.num_qubits
        if n > 1:
            multi_qubit_ops[item.operation.name] += 1
        if n == 2:
            two_qubit_ops[item.operation.name] += 1

    started = datetime.now(timezone.utc).isoformat()
    job = backend.run(compiled, shots=args.shots)
    job_id = job.job_id()
    result = job.result()
    counts = {str(k): int(v) for k, v in result.get_counts().items()}
    status = str(job.status())
    total = sum(counts.values())
    correlated = counts.get("00", 0) + counts.get("11", 0)

    report = {
        "schema_version": "1.0.0",
        "provider": "IonQ",
        "backend": "ionq_simulator",
        "execution_type": "simulator",
        "physical": False,
        "started_at": started,
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "job_id": job_id,
        "status": status,
        "shots": args.shots,
        "environment": {
            "python": platform.python_version(),
            "qiskit": qiskit.__version__,
            "qiskit_ionq": getattr(qiskit_ionq, "__version__", "unknown"),
        },
        "experiment": {
            "curve": "y^2 = x^3 + x + 4 (mod 17)",
            "valid_superposition_inputs": [[0, 2], [3, 0]],
            "order_two_point": [3, 0],
            "operation": "coherent reversible predicate; output flag toggles iff input is (3,0)",
            "logical_qubits": circuit.num_qubits,
            "logical_gate_counts": {
                str(k): int(v) for k, v in Counter(
                    gate[0] for gate in build_order_two_doubling().gates
                ).items()
            },
            "compiled_operation_counts": dict(op_counts),
            "compiled_two_qubit_operation_counts": dict(two_qubit_ops),
            "compiled_multi_qubit_operation_counts": dict(multi_qubit_ops),
            "compiled_two_qubit_operation_total": sum(two_qubit_ops.values()),
            "compiled_multi_qubit_operation_total": sum(multi_qubit_ops.values()),
            "optimization_level": 1,
        },
        "measurement": {
            "counts": counts,
            "expected_outcomes": ["00", "11"],
            "correlated_shots": correlated,
            "total_shots": total,
            "correlation_fraction": correlated / total if total else None,
        },
        "limitations": [
            "Simulator only; no physical QPU was used.",
            "Toy F17 curve only; not secp256k1 or Bitcoin Puzzle #71.",
            "This tests a small reversible exceptional-case predicate, not a complete Shor ECDLP circuit.",
            "No quantum advantage or cryptanalytic capability is claimed.",
        ],
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Saved report: {args.output}")
    return 0 if status.endswith("DONE") and total == args.shots else 1


if __name__ == "__main__":
    raise SystemExit(main())
