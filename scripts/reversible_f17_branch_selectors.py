"""Reversible arithmetic branch-selector oracle for F17 elliptic-curve addition.

Computes four one-hot selectors without a point-pair lookup table:
identity, distinct-x, ordinary doubling, and equal-x inverse (including
order-two doubling). It uses reversible XOR/equality predicates and the
gate-level F17 modular adder. For valid canonical points the selectors are
mutually exclusive and exhaustive. This is selector computation only; it
does not yet control or compose the point-addition arithmetic branches.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

try:
    from scripts.reversible_f17_addition import (
        ANCILLA_BASE as ADD_ANCILLA_BASE, X_BASE, Z_BASE,
        build_f17_modular_addition,
    )
    from scripts.toy_elliptic_curve import ToyCurve
except ModuleNotFoundError:
    from reversible_f17_addition import (
        ANCILLA_BASE as ADD_ANCILLA_BASE, X_BASE, Z_BASE,
        build_f17_modular_addition,
    )
    from toy_elliptic_curve import ToyCurve

FIELD = 17
X1, Y1, X2, Y2 = 0, 5, 10, 15
P_INFINITY, Q_INFINITY = 20, 21
SEL_IDENTITY, SEL_DISTINCT_X, SEL_DOUBLING, SEL_EQUAL_X_INVERSE = 22, 23, 24, 25
DX, DY, DYXOR = 26, 31, 36
X_EQUAL, Y_EQUAL, Y_SUM_ZERO, Y_NONZERO = 41, 42, 43, 44
FINITE, NOT_X_EQUAL = 45, 46
TEMP0, TEMP1, TEMP2 = 47, 48, 49
PRED_ANCILLA = 50
ADD_ANCILLA = 53
TOTAL_QUBITS = 56
SELECTOR_BITS = {
    "identity": SEL_IDENTITY,
    "distinct_x": SEL_DISTINCT_X,
    "doubling": SEL_DOUBLING,
    "equal_x_inverse": SEL_EQUAL_X_INVERSE,
}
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


def _zero_flag(register: int, flag: int) -> list[Gate]:
    """Toggle flag iff a five-bit register is zero; leave three ancillas clean."""
    bits = tuple(register + i for i in range(5))
    a0, a1, a2 = PRED_ANCILLA, PRED_ANCILLA + 1, PRED_ANCILLA + 2
    gates: list[Gate] = [("X", wire) for wire in bits]
    gates.extend((
        ("CCX", bits[0], bits[1], a0),
        ("CCX", a0, bits[2], a1),
        ("CCX", a1, bits[3], a2),
        ("CCX", a2, bits[4], flag),
        ("CCX", a1, bits[3], a2),
        ("CCX", a0, bits[2], a1),
        ("CCX", bits[0], bits[1], a0),
    ))
    gates.extend(("X", wire) for wire in reversed(bits))
    return gates


def _addition_block(gates: tuple[Gate, ...], addend: int, target: int) -> list[Gate]:
    mapping = [0] * 13
    for bit in range(5):
        mapping[X_BASE + bit] = addend + bit
        mapping[Z_BASE + bit] = target + bit
    for bit in range(3):
        mapping[ADD_ANCILLA_BASE + bit] = ADD_ANCILLA + bit
    mapped: list[Gate] = []
    for gate in gates:
        if gate[0] == "X":
            mapped.append(("X", mapping[gate[1]]))
        elif gate[0] == "CX":
            mapped.append(("CX", mapping[gate[1]], mapping[gate[2]]))
        else:
            mapped.append(("CCX", mapping[gate[1]], mapping[gate[2]], mapping[gate[3]]))
    return mapped


def build_branch_selector_circuit() -> ReversibleCircuit:
    addition = build_f17_modular_addition().gates
    prep: list[Gate] = []
    # x1 XOR x2 and y1 XOR y2 equality work registers.
    for bit in range(5):
        prep.extend((("CX", X1 + bit, DX + bit), ("CX", X2 + bit, DX + bit)))
        prep.extend((("CX", Y1 + bit, DYXOR + bit), ("CX", Y2 + bit, DYXOR + bit)))
        prep.append(("CX", Y2 + bit, DY + bit))
    prep.extend(_addition_block(addition, Y1, DY))

    predicates: list[Gate] = []
    predicates.extend(_zero_flag(DX, X_EQUAL))
    predicates.extend(_zero_flag(DYXOR, Y_EQUAL))
    predicates.extend(_zero_flag(DY, Y_SUM_ZERO))
    predicates.extend(_zero_flag(Y1, Y_NONZERO))
    predicates.append(("X", Y_NONZERO))  # invert zero flag into nonzero flag

    select: list[Gate] = []
    # Identity = P.infinity OR Q.infinity.
    select.extend((("CX", P_INFINITY, SEL_IDENTITY),
                   ("CX", Q_INFINITY, SEL_IDENTITY),
                   ("CCX", P_INFINITY, Q_INFINITY, SEL_IDENTITY)))
    # FINITE = NOT P.infinity AND NOT Q.infinity.
    select.extend((("X", P_INFINITY), ("X", Q_INFINITY),
                   ("CCX", P_INFINITY, Q_INFINITY, FINITE),
                   ("X", Q_INFINITY), ("X", P_INFINITY)))
    # Distinct x = finite AND NOT x_equal.
    select.extend((("X", NOT_X_EQUAL), ("CX", X_EQUAL, NOT_X_EQUAL),
                   ("CCX", FINITE, NOT_X_EQUAL, SEL_DISTINCT_X),
                   ("CX", X_EQUAL, NOT_X_EQUAL), ("X", NOT_X_EQUAL)))
    # Doubling = finite AND x_equal AND y_equal AND y_nonzero.
    select.extend((
        ("CCX", X_EQUAL, Y_EQUAL, TEMP0),
        ("CCX", TEMP0, Y_NONZERO, TEMP1),
        ("CCX", FINITE, TEMP1, SEL_DOUBLING),
        ("CCX", TEMP0, Y_NONZERO, TEMP1),
        ("CCX", X_EQUAL, Y_EQUAL, TEMP0),
    ))
    # Equal-x inverse = finite AND x_equal AND (y1+y2 == 0 mod 17).
    select.extend((
        ("CCX", FINITE, X_EQUAL, TEMP2),
        ("CCX", TEMP2, Y_SUM_ZERO, SEL_EQUAL_X_INVERSE),
        ("CCX", FINITE, X_EQUAL, TEMP2),
    ))
    # Uncompute finite.
    select.extend((("X", P_INFINITY), ("X", Q_INFINITY),
                   ("CCX", P_INFINITY, Q_INFINITY, FINITE),
                   ("X", Q_INFINITY), ("X", P_INFINITY)))

    return ReversibleCircuit(tuple(prep + predicates + select
                                   + list(reversed(predicates))
                                   + list(reversed(prep))))


def pack_state(p: tuple[int, int] | None, q: tuple[int, int] | None,
               selector_pattern: int = 0) -> int:
    for point in (p, q):
        if point is not None and (len(point) != 2 or any(not isinstance(v, int) or not 0 <= v < FIELD for v in point)):
            raise ValueError("finite point coordinates must be canonical F17 elements")
    if not 0 <= selector_pattern < 16:
        raise ValueError("selector pattern must fit four bits")
    px, py = (0, 0) if p is None else p
    qx, qy = (0, 0) if q is None else q
    return (px | (py << Y1) | (qx << X2) | (qy << Y2)
            | (int(p is None) << P_INFINITY) | (int(q is None) << Q_INFINITY)
            | (selector_pattern << SEL_IDENTITY))


def unpack_state(state: int) -> tuple[tuple[int, int] | None, tuple[int, int] | None, int, int]:
    p_inf = (state >> P_INFINITY) & 1
    q_inf = (state >> Q_INFINITY) & 1
    p = None if p_inf else (state & 31, (state >> Y1) & 31)
    q = None if q_inf else ((state >> X2) & 31, (state >> Y2) & 31)
    selectors = (state >> SEL_IDENTITY) & 15
    input_mask = (31 | (31 << Y1) | (31 << X2) | (31 << Y2)
                  | (1 << P_INFINITY) | (1 << Q_INFINITY))
    selector_mask = 15 << SEL_IDENTITY
    workspace = state & ~(input_mask | selector_mask)
    return p, q, selectors, workspace


def _expected_branch(curve: ToyCurve, p: tuple[int, int] | None,
                     q: tuple[int, int] | None) -> str:
    if p is None or q is None:
        return "identity"
    if p[0] != q[0]:
        return "distinct_x"
    if q == curve.negate(p):
        return "equal_x_inverse"
    return "doubling"


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    curve = ToyCurve(17, 1, 4)
    finite = [(x, y) for x in range(FIELD) for y in range(FIELD)
              if curve.is_on_curve((x, y))]
    group = [None, *finite]
    patterns = (0, 5, 15)
    cases = []
    branch_counts = Counter()
    for p in group:
        for q in group:
            branch = _expected_branch(curve, p, q)
            branch_counts[branch] += 1
            expected_mask = 1 << (SELECTOR_BITS[branch] - SEL_IDENTITY)
            for pattern in patterns:
                cases.append((p, q, pattern, pattern ^ expected_mask,
                              pack_state(p, q, pattern)))
    initial = [case[4] for case in cases]
    outputs = circuit.apply_batch(initial)
    for case, state in zip(cases, outputs):
        p, q, selectors, workspace = unpack_state(state)
        if (p, q, selectors, workspace) != (case[0], case[1], case[3], 0):
            raise AssertionError(f"selector mismatch P={case[0]} Q={case[1]}: {(p,q,selectors,workspace)} != {(case[0],case[1],case[3],0)}")
        if (selectors ^ case[2]).bit_count() != 1:
            raise AssertionError(f"selector delta is not one-hot for P={case[0]} Q={case[1]}: {(selectors ^ case[2]):04b}")
    restored = circuit.inverse().apply_batch(outputs)
    if restored != initial:
        raise AssertionError("inverse failed to clear selectors and restore all inputs")
    return {
        "classification": "reversible arithmetic branch-selector oracle; not point addition",
        "curve": "y^2 = x^3 + x + 4 mod 17",
        "group_order": len(group),
        "ordered_pairs_checked": len(group) ** 2,
        "output_patterns_per_pair": len(patterns),
        "basis_cases_checked": len(cases),
        "full_inverse_cases": len(restored),
        "branch_counts": {name: branch_counts[name] for name in SELECTOR_BITS},
        "all_selectors_one_hot": True,
        "all_branch_selectors_exhaustive": True,
        "all_input_points_preserved": True,
        "all_work_qubits_zero": True,
        "lookup_table_used": False,
        "qubits": TOTAL_QUBITS,
        "clean_work_qubits": TOTAL_QUBITS - 26,
        "gate_counts": circuit.gate_counts(),
        "total_gates": len(circuit.gates),
        "scope_limit": "does not run any point-addition branch; selector computation only",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = validate_circuit(build_branch_selector_circuit())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
