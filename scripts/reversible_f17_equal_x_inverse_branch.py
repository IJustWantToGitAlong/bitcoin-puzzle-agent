"""Reversible equal-x exceptional branch for F17 elliptic-curve addition.

For finite P,Q on y^2=x^3+x+4 mod 17, this circuit toggles the output
infinity flag exactly when xP=xQ and yP+yQ=0 mod 17. That includes inverse
pairs P+(-P)=O and the order-two point (3,0) doubled to O. It computes
xP XOR xQ and yP+yQ with reversible arithmetic, tests both for zero with a
clean multi-control comparator, and uncomputes all scratch. No point table.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from scripts.reversible_f17_addition import (
        ANCILLA_BASE as ADD_ANCILLA_BASE, X_BASE, Z_BASE,
        build_f17_modular_addition,
    )
    from scripts.reversible_f17_distinct_x_addition import (
        ReversibleCircuit, TOTAL_QUBITS, X1, Y1, X2, Y2,
        OUT_X, OUT_Y, OUT_INFINITY, DX, DY, MULT_ANCILLA, INV_WORK,
        pack_state, unpack_state,
    )
    from scripts.toy_elliptic_curve import ToyCurve
except ModuleNotFoundError:
    from reversible_f17_addition import (
        ANCILLA_BASE as ADD_ANCILLA_BASE, X_BASE, Z_BASE,
        build_f17_modular_addition,
    )
    from reversible_f17_distinct_x_addition import (
        ReversibleCircuit, TOTAL_QUBITS, X1, Y1, X2, Y2,
        OUT_X, OUT_Y, OUT_INFINITY, DX, DY, MULT_ANCILLA, INV_WORK,
        pack_state, unpack_state,
    )
    from toy_elliptic_curve import ToyCurve

FIELD = 17
COMPARATOR_ANCILLA_COUNT = 8
Gate = tuple[str, int] | tuple[str, int, int] | tuple[str, int, int, int]


def _addition_block(gates: tuple[Gate, ...], addend: int, target: int) -> list[Gate]:
    mapping = [0] * 13
    for bit in range(5):
        mapping[X_BASE + bit] = addend + bit
        mapping[Z_BASE + bit] = target + bit
    for bit in range(3):
        mapping[ADD_ANCILLA_BASE + bit] = MULT_ANCILLA + bit
    result: list[Gate] = []
    for gate in gates:
        if gate[0] == "X":
            result.append(("X", mapping[gate[1]]))
        elif gate[0] == "CX":
            result.append(("CX", mapping[gate[1]], mapping[gate[2]]))
        else:
            result.append(("CCX", mapping[gate[1]], mapping[gate[2]], mapping[gate[3]]))
    return result


def build_equal_x_inverse_branch() -> ReversibleCircuit:
    addition = build_f17_modular_addition().gates
    prep: list[Gate] = []
    # dx is bitwise zero exactly when x1 == x2.
    for bit in range(5):
        prep.append(("CX", X1 + bit, DX + bit))
        prep.append(("CX", X2 + bit, DX + bit))
    # dy is (y1+y2) mod 17, zero exactly for inverse y-coordinates.
    prep.extend(("CX", Y2 + bit, DY + bit) for bit in range(5))
    prep.extend(_addition_block(addition, Y1, DY))

    controls = tuple(range(DX, DX + 5)) + tuple(range(DY, DY + 5))
    ancillas = tuple(INV_WORK + i for i in range(COMPARATOR_ANCILLA_COUNT))
    predicate: list[Gate] = []
    # Turn the all-zero test into an all-one conjunction.
    predicate.extend(("X", wire) for wire in controls)
    for i in range(COMPARATOR_ANCILLA_COUNT):
        left = controls[0] if i == 0 else ancillas[i - 1]
        right = controls[1] if i == 0 else controls[i + 1]
        predicate.append(("CCX", left, right, ancillas[i]))
    predicate.append(("CCX", ancillas[-1], controls[-1], OUT_INFINITY))
    predicate.extend(reversed(predicate[10:-1]))
    predicate.extend(("X", wire) for wire in reversed(controls))
    return ReversibleCircuit(tuple(prep + predicate + list(reversed(prep))), TOTAL_QUBITS)


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    curve = ToyCurve(17, 1, 4)
    points = [(x, y) for x in range(FIELD) for y in range(FIELD)
              if curve.is_on_curve((x, y))]
    patterns = ((0, 0, 0), (21, 10, 1), (31, 31, 0))
    cases = []
    exceptional_pairs = 0
    for p in points:
        for q in points:
            expected_infinity = int(curve.add(p, q) is None)
            if expected_infinity:
                exceptional_pairs += 1
            for ox, oy, inf in patterns:
                cases.append((p, q, ox, oy, inf, expected_infinity,
                              pack_state(p, q, ox, oy, inf)))
    initial = [case[6] for case in cases]
    outputs = circuit.apply_batch(initial)
    for case, state in zip(cases, outputs):
        p, q, output, workspace = unpack_state(state)
        expected = (case[2], case[3], case[4] ^ case[5])
        if (p, q, output, workspace) != (case[0], case[1], expected, 0):
            raise AssertionError(f"equal-x exceptional mismatch P={case[0]} Q={case[1]}: {(p,q,output,workspace)} != {(case[0],case[1],expected,0)}")
    restored = circuit.inverse().apply_batch(outputs)
    if restored != initial:
        raise AssertionError("inverse failed to restore all equal-x branch inputs")
    return {
        "classification": "gate-level reversible F17 equal-x inverse-pair and order-two exceptional branch",
        "curve": "y^2 = x^3 + x + 4 mod 17",
        "predicate": "x1 XOR x2 == 0 and (y1+y2) mod 17 == 0",
        "operation": "|P,Q,Z,0^88> -> |P,Q,Z XOR (0,0,1 iff Q=-P),0^88>",
        "finite_points": len(points),
        "ordered_pairs_checked": len(points) ** 2,
        "exceptional_ordered_pairs": exceptional_pairs,
        "output_patterns_per_pair": len(patterns),
        "basis_cases_checked": len(cases),
        "full_inverse_cases": len(restored),
        "qubits": TOTAL_QUBITS,
        "clean_work_qubits": TOTAL_QUBITS - 31,
        "comparator_ancillas": COMPARATOR_ANCILLA_COUNT,
        "gate_counts": circuit.gate_counts(),
        "total_gates": len(circuit.gates),
        "lookup_table_used": False,
        "all_work_qubits_zero": True,
        "all_input_points_preserved": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = validate_circuit(build_equal_x_inverse_branch())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
