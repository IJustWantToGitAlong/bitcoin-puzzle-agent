"""Reversible F13 affine point-doubling XOR oracle.

For finite points on y^2=x^3+2 over F_13, computes 2P into an arbitrary
XOR output register and uncomputes all arithmetic scratch. This module is
the finite-y doubling branch only; identity/inverse handling and branch
selection belong to the complete point-adder composition.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from scripts.reversible_f13_arithmetic import (
    ADD_A, ADD_Z, ADD_WORK, MUL_A, MUL_B, MUL_Z, MUL_WORK, MUL_SCRATCH,
    build_f13_modular_addition, build_f13_multiply_accumulate,
)
from scripts.reversible_f13_modular_inverse import (
    X_BASE as INV_X, OUT_BASE as INV_OUT, WORK_BASE as INV_WORK,
    build_f13_modular_inverse,
)
from scripts.toy_eisenstein_ring_qrom import curve_points, point_add

FIELD = 13
WIDTH = 4

X, Y = 0, 4
OUT_X, OUT_Y, OUT_INFINITY = 8, 12, 16

X2 = 17
THREE_X2 = 21
TWO_Y = 25
INV_TWO_Y = 29
SLOPE = 33
SLOPE2 = 37
X3 = 41
X_MINUS_X3 = 45
Y3 = 49
SQUARE_COPY = 53
INV_WORK_BASE = 57
ARITH_WORK = 80
TOTAL_QUBITS = 84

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
        if not states:
            return []
        if any(not isinstance(v, int) or v < 0 or v >= (1 << self.qubit_count)
               for v in states):
            raise ValueError("basis state outside F13 doubling register")
        lane_mask = (1 << len(states)) - 1
        wires = [0] * self.qubit_count
        for lane, state in enumerate(states):
            bit = 1 << lane
            for wire in range(self.qubit_count):
                if (state >> wire) & 1:
                    wires[wire] |= bit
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


def _map_gate(g: Gate, mapping: dict[int, int]) -> Gate:
    if g[0] == "X":
        return ("X", mapping[g[1]])
    if g[0] == "CX":
        return ("CX", mapping[g[1]], mapping[g[2]])
    return ("CCX", mapping[g[1]], mapping[g[2]], mapping[g[3]])


def _mapped_add(addend: int, target: int, subtract: bool = False) -> list[Gate]:
    primitive = build_f13_modular_addition()
    gates = tuple(reversed(primitive.gates)) if subtract else primitive.gates
    mapping = {
        **{ADD_A + i: addend + i for i in range(WIDTH)},
        **{ADD_Z + i: target + i for i in range(WIDTH)},
        ADD_WORK: ARITH_WORK,
        ADD_WORK + 1: ARITH_WORK + 1,
    }
    return [_map_gate(g, mapping) for g in gates]


def _mapped_mac(a_reg: int, b_reg: int, out_reg: int) -> list[Gate]:
    primitive = build_f13_multiply_accumulate()
    mapping = {
        **{MUL_A + i: a_reg + i for i in range(WIDTH)},
        **{MUL_B + i: b_reg + i for i in range(WIDTH)},
        **{MUL_Z + i: out_reg + i for i in range(WIDTH)},
        **{MUL_WORK + i: ARITH_WORK + i for i in range(3)},
        MUL_SCRATCH: ARITH_WORK + 3,
    }
    return [_map_gate(g, mapping) for g in primitive.gates]


def _mapped_inverse() -> list[Gate]:
    primitive = build_f13_modular_inverse()
    mapping = {
        **{INV_X + i: TWO_Y + i for i in range(WIDTH)},
        **{INV_OUT + i: INV_TWO_Y + i for i in range(WIDTH)},
        **{i: INV_WORK_BASE + i - 8 for i in range(8, primitive.qubit_count)},
    }
    return [_map_gate(g, mapping) for g in primitive.gates]


def _multiply(a_reg: int, b_reg: int, out_reg: int, square: bool = False) -> list[Gate]:
    gates: list[Gate] = []
    if square:
        gates.extend(("CX", a_reg + bit, SQUARE_COPY + bit) for bit in range(WIDTH))
        gates.extend(_mapped_mac(a_reg, SQUARE_COPY, out_reg))
        gates.extend(("CX", a_reg + bit, SQUARE_COPY + bit) for bit in range(WIDTH))
    else:
        gates.extend(_mapped_mac(a_reg, b_reg, out_reg))
    return gates


def build_f13_point_doubling() -> ReversibleCircuit:
    """Build |P,Z,0^...> -> |P,Z XOR 2P,0^...> for finite F13 points.

    The caller must supply a valid finite curve point with y != 0. The
    current curve has no finite y=0 points, verified by the exhaustive tests.
    """
    compute: list[Gate] = []

    # x2 = x*x.
    compute.extend(_multiply(X, X, X2, square=True))

    # three_x2 = 3*x2.
    compute.extend(("CX", X2 + i, THREE_X2 + i) for i in range(WIDTH))
    compute.extend(_mapped_add(X2, THREE_X2))
    compute.extend(_mapped_add(X2, THREE_X2))

    # two_y = 2*y, then inv_two_y = (2*y)^(-1).
    compute.extend(("CX", Y + i, TWO_Y + i) for i in range(WIDTH))
    compute.extend(_mapped_add(Y, TWO_Y))
    compute.extend(_mapped_inverse())

    # slope = 3*x^2 / (2*y); slope2 = slope^2.
    compute.extend(_multiply(THREE_X2, INV_TWO_Y, SLOPE))
    compute.extend(_multiply(SLOPE, SLOPE, SLOPE2, square=True))

    # x3 = slope^2 - 2*x.
    compute.extend(("CX", SLOPE2 + i, X3 + i) for i in range(WIDTH))
    compute.extend(_mapped_add(X, X3, subtract=True))
    compute.extend(_mapped_add(X, X3, subtract=True))

    # y3 = slope*(x-x3) - y.
    compute.extend(("CX", X + i, X_MINUS_X3 + i) for i in range(WIDTH))
    compute.extend(_mapped_add(X3, X_MINUS_X3, subtract=True))
    compute.extend(_multiply(SLOPE, X_MINUS_X3, Y3))
    compute.extend(_mapped_add(Y, Y3, subtract=True))

    copy: list[Gate] = []
    for bit in range(WIDTH):
        copy.append(("CX", X3 + bit, OUT_X + bit))
        copy.append(("CX", Y3 + bit, OUT_Y + bit))

    return ReversibleCircuit(tuple(compute + copy + list(reversed(compute))))


def pack_state(point: tuple[int, int], output_x: int = 0,
               output_y: int = 0, output_infinity: int = 0) -> int:
    if (len(point) != 2 or any(not isinstance(v, int) or not 0 <= v < FIELD
                               for v in point)):
        raise ValueError("finite point coordinates must be canonical F13 values")
    if not (0 <= output_x < 16 and 0 <= output_y < 16
            and output_infinity in (0, 1)):
        raise ValueError("output pattern outside F13 output registers")
    x, y = point
    return (x | (y << Y) | (output_x << OUT_X)
            | (output_y << OUT_Y) | (output_infinity << OUT_INFINITY))


def unpack_state(state: int):
    point = (state & 15, (state >> Y) & 15)
    output = ((state >> OUT_X) & 15, (state >> OUT_Y) & 15,
              (state >> OUT_INFINITY) & 1)
    used = ((1 << 8) - 1) | (15 << OUT_X) | (15 << OUT_Y) | (1 << OUT_INFINITY)
    return point, output, state & ~used


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    group = curve_points(FIELD, 2)
    finite = [point for point in group if point is not None]
    if any(y == 0 for _, y in finite):
        raise AssertionError("the selected F13 curve unexpectedly has a y=0 point")

    patterns = ((0, 0, 0), (9, 6, 1), (15, 15, 0))
    cases = []
    for point in finite:
        result = point_add(point, point, FIELD, 2)
        if result is None:
            raise AssertionError("a finite point with nonzero y must not double to infinity")
        for ox, oy, oi in patterns:
            cases.append((point, (ox, oy, oi), result,
                          pack_state(point, ox, oy, oi)))

    inputs = [case[3] for case in cases]
    outputs = circuit.apply_batch(inputs)
    for case, state in zip(cases, outputs):
        got_point, got_output, workspace = unpack_state(state)
        expected_output = (case[1][0] ^ case[2][0],
                           case[1][1] ^ case[2][1], case[1][2])
        if (got_point, got_output, workspace) != (case[0], expected_output, 0):
            raise AssertionError(
                f"F13 doubling mismatch P={case[0]}: "
                f"got={(got_point, got_output, workspace)}, "
                f"expected={(case[0], expected_output, 0)}"
            )

    restored = circuit.inverse().apply_batch(outputs)
    if restored != inputs:
        raise AssertionError("full inverse did not restore every doubling basis input")

    return {
        "classification": "reversible F13 finite-point doubling XOR oracle",
        "curve": "y^2 = x^3 + 2 mod 13",
        "branch_precondition": "finite valid curve point; y != 0",
        "finite_points_checked": len(finite),
        "output_patterns_per_point": len(patterns),
        "basis_cases_checked": len(cases),
        "full_inverse_cases": len(restored),
        "all_input_points_preserved": True,
        "all_workspace_zero": True,
        "arbitrary_output_xor_patterns_checked": True,
        "lookup_table_used": False,
        "qubits": circuit.qubit_count,
        "gate_counts": circuit.gate_counts(),
        "total_gates": len(circuit.gates),
        "gate_alphabet": ["X", "CX", "CCX"],
        "phase_gates": 0,
        "scope_limit": "finite-point doubling only; no identity/inverse selector or complete point-adder composition",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write the machine-readable resource report")
    args = parser.parse_args(argv)
    report = validate_circuit(build_f13_point_doubling())
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
