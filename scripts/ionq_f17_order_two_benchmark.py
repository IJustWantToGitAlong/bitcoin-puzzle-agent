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
import traceback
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
    """Prepare a superposition of P=(0,2) and T=(3,0), then evaluate predicate."""
    logical = build_order_two_doubling()
    qc = QuantumCircuit(logical.qubit_count, 2, name="f17_order_two_predicate")
    qc.x(6)
    control = 10
    qc.h(control)
    for wire in (0, 1, 6):
        qc.cx(control, wire)
    for gate in logical.gates:
        if gate[0] == "X":
            qc.x(gate[1])
        elif gate[0] == "CX":
            qc.cx(gate[1], gate[2])
        elif gate[0] == "CCX":
            qc.ccx(gate[1], gate[2], gate[3])
        else:
            raise ValueError(f"Unsupported logical gate: {gate[0]}")
    for wire in (0, 1, 6):
        qc.cx(control, wire)
    qc.measure(control, 0)
    qc.measure(20, 1)
    return qc


def compact_active_qubits(circuit: QuantumCircuit) -> tuple[QuantumCircuit, dict[int, int]]:
    """Compact idle logical wires before transpilation; the backend may pad to its target width."""
    active = sorted({
        circuit.find_bit(qubit).index
        for instruction in circuit.data
        for qubit in instruction.qubits
    })
    mapping = {old_index: new_index for new_index, old_index in enumerate(active)}
    compact = QuantumCircuit(len(active), circuit.num_clbits, name=circuit.name)
    compact.global_phase = circuit.global_phase
    for instruction in circuit.data:
        qargs = [
            compact.qubits[mapping[circuit.find_bit(qubit).index]]
            for qubit in instruction.qubits
        ]
        cargs = [
            compact.clbits[circuit.find_bit(clbit).index]
            for clbit in instruction.clbits
        ]
        compact.append(instruction.operation, qargs, cargs)
    return compact, mapping


def write_report(path: Path, report: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    report["updated_at"] = datetime.now(timezone.utc).isoformat()
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)
    print(f"Saved report: {path}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shots", type=int, default=2048)
    parser.add_argument("--output", type=Path, default=Path("reports/ionq_f17_order_two_benchmark.json"))
    args = parser.parse_args()
    if not 1 <= args.shots <= 10000:
        parser.error("--shots must be between 1 and 10000")
    if not os.environ.get("IONQ_API_KEY"):
        parser.error("Set IONQ_API_KEY in the GitHub Actions secret; never commit it")

    started = datetime.now(timezone.utc).isoformat()
    report = {
        "schema_version": "1.1.0",
        "provider": "IonQ",
        "backend": "ionq_simulator",
        "execution_type": "simulator",
        "physical": False,
        "started_at": started,
        "completed_at": None,
        "status": "INITIALIZING",
        "job_id": None,
        "shots": args.shots,
        "environment": {
            "python": platform.python_version(),
            "qiskit": qiskit.__version__,
            "qiskit_ionq": getattr(qiskit_ionq, "__version__", "unknown"),
        },
        "diagnostic": {"status": "NOT_RUN"},
        "measurement": {"counts": {}, "expected_outcomes": ["00", "11"], "total_shots": 0},
        "error": None,
        "limitations": [
            "Simulator only; no physical QPU was used.",
            "Toy F17 curve only; not secp256k1 or Bitcoin Puzzle #71.",
            "This tests a small reversible exceptional-case predicate, not a complete Shor ECDLP circuit.",
            "No quantum advantage or cryptanalytic capability is claimed.",
        ],
    }
    write_report(args.output, report)

    try:
        provider = IonQProvider()
        backend = provider.get_backend("ionq_simulator")

        # First test service/API health with a tiny Bell-state circuit.
        diagnostic = QuantumCircuit(2, 2, name="ionq_simulator_smoke_test")
        diagnostic.h(0)
        diagnostic.cx(0, 1)
        diagnostic.measure([0, 1], [0, 1])
        diagnostic_job = backend.run(transpile(diagnostic, backend=backend), shots=128)
        report["diagnostic"]["job_id"] = diagnostic_job.job_id()
        diagnostic_result = diagnostic_job.result()
        diagnostic_counts = {str(k): int(v) for k, v in diagnostic_result.get_counts().items()}
        report["diagnostic"].update({
            "status": str(diagnostic_job.status()),
            "shots": 128,
            "counts": diagnostic_counts,
        })
        if not diagnostic_counts or sum(diagnostic_counts.values()) != 128:
            raise RuntimeError(f"Simulator smoke test returned invalid counts: {diagnostic_counts}")
        write_report(args.output, report)

        logical = build_order_two_doubling()
        circuit = build_benchmark_circuit()
        active_circuit, active_wire_map = compact_active_qubits(circuit)
        compiled = transpile(
            active_circuit,
            backend=backend,
            initial_layout=list(range(active_circuit.num_qubits)),
            optimization_level=1,
        )
        op_counts = Counter({str(k): int(v) for k, v in compiled.count_ops().items()})
        submitted_active_wires = {
            compiled.find_bit(qubit).index
            for instruction in compiled.data
            for qubit in instruction.qubits
        }
        two_qubit_ops = Counter()
        multi_qubit_ops = Counter()
        for item in compiled.data:
            n = item.operation.num_qubits
            if n == 2:
                two_qubit_ops[item.operation.name] += 1
            if n > 1:
                multi_qubit_ops[item.operation.name] += 1

        report["experiment"] = {
            "curve": "y^2 = x^3 + x + 4 (mod 17)",
            "valid_superposition_inputs": [[0, 2], [3, 0]],
            "order_two_point": [3, 0],
            "operation": "coherent reversible predicate; output flag toggles iff input is (3,0)",
            "logical_qubits": circuit.num_qubits,
            "active_qubits_after_compaction": active_circuit.num_qubits,
            "idle_qubits_removed": circuit.num_qubits - active_circuit.num_qubits,
            "submitted_qubits": compiled.num_qubits,
            "submitted_active_qubits": len(submitted_active_wires),
            "submitted_idle_qubits": compiled.num_qubits - len(submitted_active_wires),
            "active_wire_map_original_to_compact": {str(k): v for k, v in active_wire_map.items()},
            "logical_gate_counts": dict(Counter(gate[0] for gate in logical.gates)),
            "compiled_operation_counts": dict(op_counts),
            "compiled_two_qubit_operation_counts": dict(two_qubit_ops),
            "compiled_multi_qubit_operation_counts": dict(multi_qubit_ops),
            "compiled_two_qubit_operation_total": sum(two_qubit_ops.values()),
            "compiled_multi_qubit_operation_total": sum(multi_qubit_ops.values()),
            "optimization_level": 1,
        }
        report["status"] = "COMPILED"
        write_report(args.output, report)

        job = backend.run(compiled, shots=args.shots)
        report["job_id"] = job.job_id()
        report["status"] = "SUBMITTED"
        write_report(args.output, report)

        result = job.result()
        counts = {str(k): int(v) for k, v in result.get_counts().items()}
        total = sum(counts.values())
        correlated = counts.get("00", 0) + counts.get("11", 0)
        report["measurement"] = {
            "counts": counts,
            "expected_outcomes": ["00", "11"],
            "correlated_shots": correlated,
            "total_shots": total,
            "correlation_fraction": correlated / total if total else None,
        }
        report["status"] = str(job.status())
        report["completed_at"] = datetime.now(timezone.utc).isoformat()
        write_report(args.output, report)
        return 0 if report["status"].endswith("DONE") and total == args.shots else 1

    except Exception as exc:
        report["status"] = "FAILED"
        report["completed_at"] = datetime.now(timezone.utc).isoformat()
        report["error"] = {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc()[-12000:],
        }
        write_report(args.output, report)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
