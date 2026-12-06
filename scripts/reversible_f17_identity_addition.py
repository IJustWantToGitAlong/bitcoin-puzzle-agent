"""Reversible identity-input branch for F17 elliptic-curve addition.

Points use a canonical encoding: finite (x,y,flag=0), infinity (0,0,flag=1).
This circuit implements the XOR-output identity cases:
  O + Q = Q, P + O = P, O + O = O.
For finite-finite inputs it is the identity operation, leaving that branch to
the arithmetic distinct-x/doubling/inverse circuits. No lookup table is used.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

try:
    from scripts.toy_elliptic_curve import ToyCurve
except ModuleNotFoundError:
    # Direct execution places scripts/, not the repository root, on sys.path.
    from toy_elliptic_curve import ToyCurve

FIELD = 17
PX = 0
PY = 5
QX = 10
QY = 15
P_INFINITY = 20
Q_INFINITY = 21
OUT_X = 22
OUT_Y = 27
OUT_INFINITY = 32
P_ONLY = 33
Q_ONLY = 34
TOTAL_QUBITS = 35
Gate = tuple[str, int] | tuple[str, int, int] | tuple[str, int, int, int]


@dataclass(frozen=True)
class ReversibleCircuit:
    gates: tuple[Gate, ...]
    qubit_count: int = TOTAL_QUBITS

    def inverse(self) -> "ReversibleCircuit":
        return ReversibleCircuit(tuple(reversed(self.gates)), self.qubit_count)

    def gate_counts(self) -> dict[str, int]:
        counts = Counter(g[0] for g in self.gates)
        return {name: counts.get(name, 0) for name in ("X", "CX", "CCX")}

    def apply_batch(self, states: list[int]) -> list[int]:
        lane_mask = (1 << len(states)) - 1
        wires = [0] * self.qubit_count
        for lane, state in enumerate(states):
            for wire in range(self.qubit_count):
                if (state >> wire) & 1:
                    wires[wire] |= 1 << lane
        for gate in self.gates:
            if gate[0] == "X":
                wires[gate[1]] ^= lane_mask
            elif gate[0] == "CX":
                wires[gate[2]] ^= wires[gate[1]]
            else:
                wires[gate[3]] ^= wires[gate[1]] & wires[gate[2]]
        outputs = [0] * len(states)
        for wire, lanes in enumerate(wires):
            while lanes:
                bit = lanes & -lanes
                outputs[bit.bit_length() - 1] |= 1 << wire
                lanes ^= bit
        return outputs


def build_identity_addition_branch() -> ReversibleCircuit:
    gates: list[Gate] = []
    # p_only = P.infinity AND NOT Q.infinity.
    gates.extend((("X", Q_INFINITY), ("CCX", P_INFINITY, Q_INFINITY, P_ONLY), ("X", Q_INFINITY)))
    # q_only = NOT P.infinity AND Q.infinity.
    gates.extend((("X", P_INFINITY), ("CCX", P_INFINITY, Q_INFINITY, Q_ONLY), ("X", P_INFINITY)))
    # O+Q=Q and P+O=P. These are controlled XOR copies.
    for bit in range(5):
        gates.append(("CCX", P_ONLY, QX + bit, OUT_X + bit))
        gates.append(("CCX", Q_ONLY, PX + bit, OUT_X + bit))
        gates.append(("CCX", P_ONLY, QY + bit, OUT_Y + bit))
        gates.append(("CCX", Q_ONLY, PY + bit, OUT_Y + bit))
    # O+O=O. For one identity input, output is finite and this bit stays untouched.
    gates.append(("CCX", P_INFINITY, Q_INFINITY, OUT_INFINITY))
    # Clean both branch flags.
    gates.extend((("X", P_INFINITY), ("CCX", P_INFINITY, Q_INFINITY, Q_ONLY), ("X", P_INFINITY)))
    gates.extend((("X", Q_INFINITY), ("CCX", P_INFINITY, Q_INFINITY, P_ONLY), ("X", Q_INFINITY)))
    return ReversibleCircuit(tuple(gates))


def pack_state(p: tuple[int, int] | None, q: tuple[int, int] | None,
               output_x: int = 0, output_y: int = 0, infinity: int = 0) -> int:
    for point in (p, q):
        if point is not None and (len(point) != 2 or any(not isinstance(v, int) or not 0 <= v < FIELD for v in point)):
            raise ValueError("finite point coordinates must be canonical F17 elements")
    if not (0 <= output_x < 32 and 0 <= output_y < 32 and infinity in (0, 1)):
        raise ValueError("output does not fit its register")
    px, py = (0, 0) if p is None else p
    qx, qy = (0, 0) if q is None else q
    return (px | (py << PY) | (qx << QX) | (qy << QY)
            | (int(p is None) << P_INFINITY) | (int(q is None) << Q_INFINITY)
            | (output_x << OUT_X) | (output_y << OUT_Y) | (infinity << OUT_INFINITY))


def unpack_state(state: int) -> tuple[tuple[int, int] | None, tuple[int, int] | None,
                                       tuple[int, int, int], int]:
    p_flag = (state >> P_INFINITY) & 1
    q_flag = (state >> Q_INFINITY) & 1
    p_coords = (state & 31, (state >> PY) & 31)
    q_coords = ((state >> QX) & 31, (state >> QY) & 31)
    p = None if p_flag else p_coords
    q = None if q_flag else q_coords
    output = ((state >> OUT_X) & 31, (state >> OUT_Y) & 31, (state >> OUT_INFINITY) & 1)
    input_mask = 31 | (31 << PY) | (31 << QX) | (31 << QY) | (1 << P_INFINITY) | (1 << Q_INFINITY)
    output_mask = (31 << OUT_X) | (31 << OUT_Y) | (1 << OUT_INFINITY)
    return p, q, output, state & ~(input_mask | output_mask)


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    curve = ToyCurve(17, 1, 4)
    finite = [(x, y) for x in range(FIELD) for y in range(FIELD) if curve.is_on_curve((x, y))]
    group = [None, *finite]
    patterns = ((0, 0, 0), (21, 10, 1), (31, 31, 0))
    cases = []
    identity_cases = 0
    for p in group:
        for q in group:
            result = curve.add(p, q)
            identity_case = p is None or q is None
            identity_cases += int(identity_case)
            # This branch only handles identity inputs; finite-finite is a no-op.
            branch_result = result if identity_case else None
            for ox, oy, inf in patterns:
                expected = (ox, oy, inf)
                if identity_case:
                    if branch_result is None:
                        expected = (ox, oy, inf ^ 1)
                    else:
                        rx, ry = (0, 0) if branch_result is None else branch_result
                        expected = (ox ^ rx, oy ^ ry, inf ^ int(branch_result is None))
                cases.append((p, q, expected, pack_state(p, q, ox, oy, inf)))
    initial = [case[3] for case in cases]
    outputs = circuit.apply_batch(initial)
    for case, state in zip(cases, outputs):
        p, q, output, workspace = unpack_state(state)
        if (p, q, output, workspace) != (case[0], case[1], case[2], 0):
            raise AssertionError(f"identity branch mismatch P={case[0]} Q={case[1]}: {(p,q,output,workspace)} != {(case[0],case[1],case[2],0)}")
    restored = circuit.inverse().apply_batch(outputs)
    if restored != initial:
        raise AssertionError("inverse failed to restore all identity branch inputs")
    return {
        "classification": "exact reversible F17 identity-input addition branch; finite-finite inputs are unchanged",
        "curve": "y^2 = x^3 + x + 4 mod 17",
        "group_elements_including_infinity": len(group),
        "ordered_group_pairs_checked": len(group) ** 2,
        "pairs_with_at_least_one_identity": identity_cases,
        "output_patterns_per_pair": len(patterns),
        "basis_cases_checked": len(cases),
        "full_inverse_cases": len(restored),
        "qubits": TOTAL_QUBITS,
        "clean_work_qubits": 2,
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
    report = validate_circuit(build_identity_addition_branch())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
