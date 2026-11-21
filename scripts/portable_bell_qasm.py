"""Provider-neutral OpenQASM 2 Bell-state tomography/calibration circuit bundle.

This builds only small two-qubit experiment circuits. It performs no hardware
submission and contains no cryptographic oracle or private-key material.
"""
import argparse
import json
from pathlib import Path

BASES = ("X", "Y", "Z")


def _basis_eigenstate_preparation(basis: str, qubit: int, bit: int) -> list[str]:
    """Prepare the eigenstate labelled by bit in the requested Pauli basis."""
    if basis == "X":
        return ([f"x q[{qubit}];"] if bit else []) + [f"h q[{qubit}];"]
    if basis == "Y":
        return ([f"x q[{qubit}];"] if bit else []) + [f"h q[{qubit}];", f"s q[{qubit}];"]
    if basis == "Z":
        return [f"x q[{qubit}];"] if bit else []
    raise ValueError(f"Unsupported Pauli basis: {basis!r}")


def _basis_rotation(basis: str, qubit: int) -> list[str]:
    if basis == "X":
        return [f"h q[{qubit}];"]
    if basis == "Y":
        return [f"sdg q[{qubit}];", f"h q[{qubit}];"]
    if basis == "Z":
        return []
    raise ValueError(f"Unsupported Pauli basis: {basis!r}")


def _qasm(body: list[str], classical_bits: int = 2) -> str:
    lines = [
        "OPENQASM 2.0;",
        'include "qelib1.inc";',
        "qreg q[2];",
        f"creg c[{classical_bits}];",
        *body,
    ]
    return "\n".join(lines) + "\n"


def build_portable_bell_circuits() -> dict:
    """Return a deterministic manifest for 9 tomography + 12 calibration circuits."""
    circuits = []
    for b0 in BASES:
        for b1 in BASES:
            circuit_id = f"tomo_{b0.lower()}{b1.lower()}"
            body = ["h q[0];", "cx q[0],q[1];"]
            body.extend(_basis_rotation(b0, 0))
            body.extend(_basis_rotation(b1, 1))
            body.extend(["measure q[0] -> c[0];", "measure q[1] -> c[1];"])
            circuits.append({
                "circuit_id": circuit_id,
                "role": "measurement",
                "basis": b0 + b1,
                "qubits_measured": [0, 1],
                "classical_bit_map": {"0": 0, "1": 1},
                "qasm": _qasm(body, classical_bits=2),
            })

    for qubit in (0, 1):
        for basis in BASES:
            for prepared_bit in (0, 1):
                circuit_id = f"cal_q{qubit}_{basis.lower()}_{prepared_bit}"
                body = _basis_eigenstate_preparation(basis, qubit, prepared_bit)
                body.extend(_basis_rotation(basis, qubit))
                body.append(f"measure q[{qubit}] -> c[0];")
                circuits.append({
                    "circuit_id": circuit_id,
                    "role": "calibration",
                    "basis": basis,
                    "qubit": qubit,
                    "prepared_bit": prepared_bit,
                    "qubits_measured": [qubit],
                    "classical_bit_map": {"0": qubit},
                    "qasm": _qasm(body, classical_bits=1),
                })

    return {
        "schema_version": "1.0.0",
        "experiment": "two-qubit Bell-state tomography with basis-dependent readout calibration",
        "circuit_count": len(circuits),
        "tomography_circuit_count": 9,
        "calibration_circuit_count": 12,
        "circuits": circuits,
        "limitations": [
            "OpenQASM 2 circuit generation only; no provider transpilation is performed.",
            "This bundle is provider-neutral but device-native gates, connectivity, and measurement semantics must be checked.",
            "No hardware job is submitted and no physical results are claimed.",
        ],
    }


def write_bundle(output_dir: Path) -> dict:
    manifest = build_portable_bell_circuits()
    qasm_dir = output_dir / "qasm"
    qasm_dir.mkdir(parents=True, exist_ok=True)
    manifest_circuits = []
    for circuit in manifest["circuits"]:
        file_name = circuit["circuit_id"] + ".qasm"
        (qasm_dir / file_name).write_text(circuit["qasm"], encoding="utf-8")
        item = {key: value for key, value in circuit.items() if key != "qasm"}
        item["qasm_file"] = "qasm/" + file_name
        manifest_circuits.append(item)
    output = {key: value for key, value in manifest.items() if key != "circuits"}
    output["circuits"] = manifest_circuits
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    return {"manifest_path": str(manifest_path), "circuit_count": len(manifest_circuits)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="portable_bell_qasm", type=Path)
    args = parser.parse_args()
    result = write_bundle(args.output_dir)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
