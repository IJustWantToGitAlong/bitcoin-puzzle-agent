"""Exact reversible lookup oracle for a tiny elliptic-curve subgroup.

The output encodes the subgroup coordinate r for f(u,v)=uP+vQ as rP,
not affine (x,y) coordinates. The lookup table is classically precomputed.
This is a reversible toy oracle circuit, not a full Shor ECDLP circuit.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

MODULUS = 17
CURVE_A = 1
CURVE_B = 4
GENERATOR = (4, 2)
GENERATOR_ORDER = 7
KNOWN_LOG = 3
PUBLIC_POINT = (16, 6)  # Q = 3P
U_WIRES = list(range(0, 3))
V_WIRES = list(range(3, 6))
OUTPUT_WIRES = list(range(6, 9))
ANCILLA_WIRES = list(range(9, 13))
TOTAL_QUBITS = 13


def _x(wire: int) -> tuple:
    return ("x", wire)


def _cx(control: int, target: int) -> tuple:
    return ("cx", control, target)


def _ccx(first: int, second: int, target: int) -> tuple:
    return ("ccx", first, second, target)


def append_mcx(gates: list[tuple], controls: list[int], target: int,
               ancillas: list[int]) -> None:
    """Append an exact positive multi-controlled X using clean Toffoli work bits."""
    count = len(controls)
    if count == 0:
        gates.append(_x(target))
    elif count == 1:
        gates.append(_cx(controls[0], target))
    elif count == 2:
        gates.append(_ccx(controls[0], controls[1], target))
    else:
        needed = count - 2
        chain = ancillas[:needed]
        if len(chain) != needed:
            raise ValueError("insufficient clean ancillas for multi-controlled X")
        gates.append(_ccx(controls[0], controls[1], chain[0]))
        for index in range(2, count - 1):
            gates.append(_ccx(chain[index - 2], controls[index], chain[index - 1]))
        gates.append(_ccx(chain[-1], controls[-1], target))
        for index in range(count - 2, 1, -1):
            gates.append(_ccx(chain[index - 2], controls[index], chain[index - 1]))
        gates.append(_ccx(controls[0], controls[1], chain[0]))


def append_mcx_pattern(gates: list[tuple], controls: list[int],
                       values: list[int], target: int,
                       ancillas: list[int]) -> None:
    if len(controls) != len(values):
        raise ValueError("control wires and pattern values must have equal length")
    negative = [wire for wire, value in zip(controls, values) if value == 0]
    gates.extend(_x(wire) for wire in negative)
    append_mcx(gates, controls, target, ancillas)
    gates.extend(_x(wire) for wire in reversed(negative))


def group_coordinate(u: int, v: int) -> int:
    """Return r where uP+vQ=rP, with Q=3P and coordinates modulo 7."""
    if not isinstance(u, int) or not isinstance(v, int) or u < 0 or v < 0:
        raise ValueError("u and v must be nonnegative integers")
    return (u + KNOWN_LOG * v) % GENERATOR_ORDER


def oracle_value(u: int, v: int, output: int) -> int:
    return output ^ group_coordinate(u, v)


def build_oracle() -> list[tuple]:
    gates: list[tuple] = []
    controls = U_WIRES + V_WIRES
    for u in range(8):
        for v in range(8):
            value = group_coordinate(u, v)
            pattern = [(u >> bit) & 1 for bit in range(3)]
            pattern += [(v >> bit) & 1 for bit in range(3)]
            for bit, target in enumerate(OUTPUT_WIRES):
                if (value >> bit) & 1:
                    append_mcx_pattern(
                        gates, controls, pattern, target, ANCILLA_WIRES
                    )
    return gates


def apply_gate(state: int, gate: tuple) -> int:
    kind = gate[0]
    if kind == "x":
        return state ^ (1 << gate[1])
    if kind == "cx":
        _, control, target = gate
        return state ^ ((1 << target) if (state >> control) & 1 else 0)
    if kind == "ccx":
        _, first, second, target = gate
        active = ((state >> first) & 1) and ((state >> second) & 1)
        return state ^ ((1 << target) if active else 0)
    raise ValueError(f"unsupported gate {kind!r}")


def apply_circuit(state: int, gates: list[tuple]) -> int:
    for gate in gates:
        state = apply_gate(state, gate)
    return state


def read_register(state: int, wires: list[int]) -> int:
    return sum(((state >> wire) & 1) << bit for bit, wire in enumerate(wires))


def build_report() -> dict:
    gates = build_oracle()
    counts = Counter(gate[0] for gate in gates)
    cases = 0
    correct = True
    inputs_preserved = True
    ancillas_clean = True
    inverse_restores = True
    for u in range(8):
        for v in range(8):
            for output in range(8):
                initial = u | (v << 3) | (output << 6)
                transformed = apply_circuit(initial, gates)
                cases += 1
                correct &= read_register(transformed, OUTPUT_WIRES) == oracle_value(u, v, output)
                inputs_preserved &= (
                    read_register(transformed, U_WIRES) == u
                    and read_register(transformed, V_WIRES) == v
                )
                ancillas_clean &= read_register(transformed, ANCILLA_WIRES) == 0
                inverse_restores &= apply_circuit(
                    transformed, list(reversed(gates))
                ) == initial

    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "exact reversible lookup circuit for a tiny elliptic-curve subgroup coordinate; not affine point-addition arithmetic, not a complete Shor circuit",
        "curve": {
            "equation": "y^2 = x^3 + x + 4 (mod 17)",
            "generator_P": list(GENERATOR),
            "public_point_Q": list(PUBLIC_POINT),
            "Q_equals_dP": KNOWN_LOG,
            "subgroup_order": GENERATOR_ORDER,
        },
        "oracle": {
            "function": "f(u,v)=uP+vQ=(u+3v)P",
            "unitary": "|u,v,z> -> |u,v,z XOR encode((u+3v) mod 7)>",
            "encoding": "3-bit canonical subgroup coordinate r in 0..6; coordinate r represents affine point rP",
            "input_domain": "all 3-bit u and v values, interpreted modulo subgroup order",
            "output_register": "3-bit XOR target",
            "classical_lookup_precomputation": True,
        },
        "registers": {
            "u_bits": 3,
            "v_bits": 3,
            "output_bits": 3,
            "clean_ancilla_bits": 4,
            "total_logical_qubits": TOTAL_QUBITS,
        },
        "gate_counts": {
            "x": counts.get("x", 0),
            "cx": counts.get("cx", 0),
            "ccx": counts.get("ccx", 0),
            "total_gates": len(gates),
        },
        "verification": {
            "basis_cases_checked": cases,
            "expected_basis_cases": 512,
            "all_outputs_match_group_coordinate_oracle": correct,
            "all_input_registers_preserved": inputs_preserved,
            "all_clean_ancillas_restored": ancillas_clean,
            "inverse_restores_all_basis_cases": inverse_restores,
        },
        "limitations": [
            "The table is classically precomputed from the known toy relation Q=3P; this circuit does not discover the discrete logarithm.",
            "The output stores a subgroup index r, not affine x/y coordinates. It is a valid reversible encoding of this cyclic group element but does not implement reversible affine elliptic-curve point addition.",
            "This is only an oracle component. It has no superposition preparation, QFT, measurement, or classical continued-fraction post-processing.",
            "The field F17 and subgroup order 7 are pedagogical toy parameters, not secp256k1.",
            "No Bitcoin address or candidate private key is searched; no real key material is generated; no physical QPU job is submitted.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="optional JSON report path")
    args = parser.parse_args()
    report = build_report()
    print(json.dumps(report, indent=2))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    checks = report["verification"]
    if not all(checks[key] for key in (
        "all_outputs_match_group_coordinate_oracle",
        "all_input_registers_preserved",
        "all_clean_ancillas_restored",
        "inverse_restores_all_basis_cases",
    )):
        raise SystemExit("reversible toy EC lookup oracle verification failed")


if __name__ == "__main__":
    main()
