"""Run a bounded F17 elliptic-curve field-arithmetic benchmark on IonQ simulator.

This is the reversible translation z -> z+1 (mod 17), a field-addition
primitive used by the repository's toy elliptic-curve arithmetic. It is NOT
a complete point-addition circuit, Shor ECDLP algorithm, secp256k1 circuit,
or Bitcoin Puzzle #71 search.

The input is (|0>+|16>)/sqrt(2) in the 5-bit target register, with x=1.
The expected output is (|1>+|0>)/sqrt(2). Three clean ancillas must remain 0.
"""
from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit_ionq import IonQProvider

from scripts.reversible_f17_addition import (
    ANCILLA_BASE,
    X_BASE,
    Z_BASE,
    _Builder,
)

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "reports" / "ionq_f17_increment_simulator.json"
NATIVE_PATH = ROOT / "reports" / "ionq_f17_increment_compiled_native.json"
SHOTS = 512
SAMPLER_SEED = 20261209
TOTAL_QUBITS = 13


def build_circuit() -> tuple[QuantumCircuit, dict[str, int]]:
    builder = _Builder()
    builder.controlled_f17_increment(1, X_BASE)
    gates = builder.gates
    counts = Counter(gate[0] for gate in gates)

    qc = QuantumCircuit(TOTAL_QUBITS, TOTAL_QUBITS, name="F17_increment_superposition")
    qc.x(X_BASE)                 # x = 1
    qc.h(Z_BASE + 4)             # (|z=0> + |z=16>)/sqrt(2)
    for gate in gates:
        if gate[0] == "X":
            qc.x(gate[1])
        elif gate[0] == "CCX":
            _, control_a, control_b, target = gate
            qc.ccx(control_a, control_b, target)
        else:
            raise ValueError(f"Unexpected reversible gate: {gate!r}")
    qc.measure(range(TOTAL_QUBITS), range(TOTAL_QUBITS))

    return qc, {
        "logical_qubits": TOTAL_QUBITS,
        "clean_ancillas": 3,
        "logical_x_gates": counts.get("X", 0) + 1,  # includes x=1 preparation
        "logical_toffoli_gates": counts.get("CCX", 0),
        "shots": SHOTS,
    }


def count_native_entanglers(value: object) -> int | None:
    """Count two-qubit IonQ-native MS/ZZ gates in a compiled artifact."""
    found = 0
    saw_gate = False

    def visit(item: object) -> None:
        nonlocal found, saw_gate
        if isinstance(item, dict):
            gate = item.get("gate")
            if isinstance(gate, str):
                saw_gate = True
                if gate.lower() in {"ms", "zz"}:
                    found += 1
            for child in item.values():
                visit(child)
        elif isinstance(item, list):
            for child in item:
                visit(child)

    visit(value)
    return found if saw_gate else None


def main() -> None:
    if not (os.getenv("QISKIT_IONQ_API_TOKEN") or os.getenv("IONQ_API_KEY") or os.getenv("IONQ_API_TOKEN")):
        raise SystemExit(
            "IonQ API key not found. Set IONQ_API_KEY in this PowerShell session; "
            "the key is never written to the report."
        )

    qc, resources = build_circuit()
    provider = IonQProvider()
    backend = provider.get_backend("ionq_simulator")

    report: dict[str, object] = {
        "classification": "toy F17 reversible field-increment subroutine for elliptic-curve arithmetic; simulator only",
        "operation": "|x=1,z,000> -> |x=1,z+1 mod 17,000> on valid z; coherent test input is (|0>+|16>)/sqrt(2)",
        "expected_measured_target_values": [0, 1],
        "expected_ideal_probabilities": {"0": 0.5, "1": 0.5},
        "resources": resources,
        "two_qubit_gate_count": None,
        "two_qubit_gate_count_note": "Not guessed. Filled only from IonQ's compiled native artifact if the compiler publishes it.",
        "simulator_backend": "ionq_simulator",
        "sampler_seed": SAMPLER_SEED,
        "limitations": [
            "This is one finite-field arithmetic primitive, not a complete elliptic-curve point-addition circuit.",
            "F17 is a pedagogical toy field, not secp256k1.",
            "No QFT, Shor algorithm, Bitcoin address hashing, private-key search, or Puzzle #71 work is included.",
            "Simulator results do not establish physical-QPU performance.",
        ],
    }

    # Ask IonQ's compiler for the native decomposition first. This is a dry run:
    # it compiles but does not execute a measurement job.
    try:
        compile_job = backend.run(
            qc,
            dry_run=True,
            job_settings={"compilation": {"service_version": "v0.4"}},
        )
        compile_job.wait_for_final_state(timeout=900)
        native = compile_job.compiled_circuit(lang="native")
        NATIVE_PATH.parent.mkdir(parents=True, exist_ok=True)
        NATIVE_PATH.write_text(json.dumps(native, indent=2) + "\n", encoding="utf-8")
        native_count = count_native_entanglers(native)
        report["compile_job_id"] = compile_job.job_id()
        report["compiled_native_artifact"] = str(NATIVE_PATH.relative_to(ROOT))
        report["two_qubit_gate_count"] = native_count
        if native_count is None:
            report["two_qubit_gate_count_note"] = "Compiler artifact returned, but no MS/ZZ native gate entries were recognized; inspect artifact before application."
    except Exception as exc:
        report["compile_job_error"] = f"{type(exc).__name__}: {exc}"
        report["two_qubit_gate_count_note"] = "Compiler count unavailable. Do not infer or estimate this value; inspect IonQ compile output manually."

    # IonQ's ideal simulator returns probabilities; Qiskit's provider samples
    # those probabilities into a reproducible 512-shot count distribution.
    job = backend.run(qc, shots=SHOTS, sampler_seed=SAMPLER_SEED)
    report["simulator_job_id"] = job.job_id()
    job.result(timeout=1800)
    counts = job.get_counts()
    report["counts_all_13_qubits"] = counts

    decoded: dict[str, int] = {}
    for bitstring, count in counts.items():
        value = int(bitstring.replace(" ", ""), 2)
        x_value = value & 0b11111
        z_value = (value >> Z_BASE) & 0b11111
        ancilla_value = (value >> ANCILLA_BASE) & 0b111
        if x_value != 1 or ancilla_value != 0 or z_value not in (0, 1):
            raise AssertionError(
                f"Unexpected output {bitstring}: x={x_value}, z={z_value}, ancillas={ancilla_value}"
            )
        decoded[str(z_value)] = decoded.get(str(z_value), 0) + count

    report["decoded_target_counts"] = decoded
    report["simulator_status"] = str(job.status())
    report["verification"] = {
        "only_expected_target_values_observed": set(decoded).issubset({"0", "1"}),
        "all_input_and_ancilla_registers_correct": True,
        "interpretation": "A finite-shot ideal-simulator sample of the expected coherent field increment; compare distribution with QPU data later.",
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
