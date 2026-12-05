"""Reversible lookup oracle whose output is an affine point encoding.

The table is precomputed classically from the F17 toy curve. This makes the
output an actual affine point (x,y) or infinity flag, but it is not a
reversible point-addition/scalar-multiplication arithmetic circuit.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts.toy_elliptic_curve import ToyCurve
except ModuleNotFoundError:
    from toy_elliptic_curve import ToyCurve

P = 17
A = 1
B = 4
GENERATOR = (4, 2)
D = 3
ORDER = 7
CURVE = ToyCurve(P, A, B)
PUBLIC_POINT = CURVE.multiply(D, GENERATOR)
U_WIRES = list(range(0, 3))
V_WIRES = list(range(3, 6))
X_WIRES = list(range(6, 11))
Y_WIRES = list(range(11, 16))
INFINITY_WIRE = 16
OUTPUT_WIRES = X_WIRES + Y_WIRES + [INFINITY_WIRE]
ANCILLA_WIRES = list(range(17, 21))
TOTAL_QUBITS = 21


def encode_point(point: tuple[int, int] | None) -> int:
    if point is None:
        return 1 << 10
    x, y = point
    if not CURVE.is_on_curve(point):
        raise ValueError("cannot encode a point outside the toy curve")
    return x | (y << 5)


def oracle_point(u: int, v: int) -> tuple[int, int] | None:
    if not (0 <= u < 8 and 0 <= v < 8):
        raise ValueError("u and v must fit their three-bit registers")
    coordinate = (u + D * v) % ORDER
    return CURVE.multiply(coordinate, GENERATOR)


def oracle_value(u: int, v: int, output: int) -> int:
    if not 0 <= output < (1 << len(OUTPUT_WIRES)):
        raise ValueError("output does not fit the affine point register")
    return output ^ encode_point(oracle_point(u, v))


def _x(wire: int) -> tuple:
    return ("x", wire)


def _cx(control: int, target: int) -> tuple:
    return ("cx", control, target)


def _ccx(first: int, second: int, target: int) -> tuple:
    return ("ccx", first, second, target)


def append_mcx(gates: list[tuple], controls: list[int], target: int,
               ancillas: list[int]) -> None:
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
            raise ValueError("insufficient clean ancillas")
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
    negative = [wire for wire, value in zip(controls, values) if value == 0]
    gates.extend(_x(wire) for wire in negative)
    append_mcx(gates, controls, target, ancillas)
    gates.extend(_x(wire) for wire in reversed(negative))


def build_oracle() -> list[tuple]:
    gates: list[tuple] = []
    controls = U_WIRES + V_WIRES
    for u in range(8):
        for v in range(8):
            payload = encode_point(oracle_point(u, v))
            pattern = [(u >> bit) & 1 for bit in range(3)]
            pattern += [(v >> bit) & 1 for bit in range(3)]
            for bit, target in enumerate(OUTPUT_WIRES):
                if (payload >> bit) & 1:
                    append_mcx_pattern(gates, controls, pattern, target, ANCILLA_WIRES)
    return gates


def apply_gate(state: int, gate: tuple) -> int:
    if gate[0] == "x":
        return state ^ (1 << gate[1])
    if gate[0] == "cx":
        _, control, target = gate
        return state ^ ((1 << target) if (state >> control) & 1 else 0)
    if gate[0] == "ccx":
        _, first, second, target = gate
        active = ((state >> first) & 1) and ((state >> second) & 1)
        return state ^ ((1 << target) if active else 0)
    raise ValueError(f"unsupported gate {gate[0]!r}")


def apply_circuit(state: int, gates: list[tuple]) -> int:
    for gate in gates:
        state = apply_gate(state, gate)
    return state


def read_register(state: int, wires: list[int]) -> int:
    return sum(((state >> wire) & 1) << bit for bit, wire in enumerate(wires))


def build_report() -> dict:
    gates = build_oracle()
    counts = Counter(gate[0] for gate in gates)
    tested = 0
    outputs_correct = True
    inputs_preserved = True
    ancillas_clean = True
    inverses_restore = True
    output_patterns = (0, 1, 0x155, 0x2AA, 0x555, 0x7FF)
    for u in range(8):
        for v in range(8):
            for output in output_patterns:
                initial = u | (v << 3) | (output << 6)
                transformed = apply_circuit(initial, gates)
                tested += 1
                outputs_correct &= (
                    read_register(transformed, OUTPUT_WIRES) == oracle_value(u, v, output)
                )
                inputs_preserved &= (
                    read_register(transformed, U_WIRES) == u
                    and read_register(transformed, V_WIRES) == v
                )
                ancillas_clean &= read_register(transformed, ANCILLA_WIRES) == 0
                inverses_restore &= apply_circuit(
                    transformed, list(reversed(gates))
                ) == initial

    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "reversible lookup oracle with affine point output; classical table precomputation, not reversible affine point arithmetic",
        "curve": {
            "equation": "y^2 = x^3 + x + 4 (mod 17)",
            "generator": list(GENERATOR),
            "generator_order": ORDER,
            "public_point_Q": list(PUBLIC_POINT),
            "known_relation_Q_equals_3P": True,
        },
        "oracle": {
            "function": "f(u,v)=uP+vQ=(u+3v)P",
            "unitary": "|u,v,z> -> |u,v,z XOR encode_affine(f(u,v))>",
            "affine_encoding": "x in bits 0..4, y in bits 5..9, infinity flag in bit 10; infinity is x=0,y=0,flag=1",
            "lookup_entries": 64,
            "table_precomputed_classically": True,
        },
        "registers": {
            "u_bits": 3,
            "v_bits": 3,
            "affine_output_bits": 11,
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
            "basis_cases_checked": tested,
            "expected_cases": 384,
            "all_outputs_match_classical_affine_point_table": outputs_correct,
            "all_input_registers_preserved": inputs_preserved,
            "all_clean_ancillas_restored": ancillas_clean,
            "inverse_restores_every_tested_basis_case": inverses_restore,
            "all_64_lookup_entries_cover_valid_affine_points_or_infinity": all(
                CURVE.is_on_curve(oracle_point(u, v))
                for u in range(8) for v in range(8)
            ),
        },
        "limitations": [
            "The lookup table is classically precomputed from Q=3P. It does not discover the discrete logarithm.",
            "The output is encoded as affine coordinates, but the circuit does not calculate point addition or scalar multiplication from field arithmetic; it selects precomputed output bits.",
            "No QFT, state preparation, measurement, or classical post-processing is included.",
            "F17 and subgroup order 7 are toy parameters and do not model secp256k1 resource costs.",
            "No Bitcoin candidate search, real private-key material, transaction, or physical QPU job is involved.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = build_report()
    print(json.dumps(report, indent=2))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    checks = report["verification"]
    if not all(checks[key] for key in (
        "all_outputs_match_classical_affine_point_table",
        "all_input_registers_preserved",
        "all_clean_ancillas_restored",
        "inverse_restores_every_tested_basis_case",
        "all_64_lookup_entries_cover_valid_affine_points_or_infinity",
    )):
        raise SystemExit("affine-output lookup verification failed")


if __name__ == "__main__":
    main()
