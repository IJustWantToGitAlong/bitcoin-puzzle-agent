"""Arithmetic reversible F17 elliptic-curve addition for distinct x coordinates.

Implements an XOR-output oracle on the restricted domain x1 != x2:
|P,Q,Z,0^88> -> |P,Q,Z XOR encode(P+Q),0^88>.
The slope, affine output, and all temporary values are computed from the
F17 adder, variable multiplier, and Fermat inverse circuit. No point-output
lookup table is used. Exceptional cases and doubling are intentionally
excluded and will be separate reversible branches.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

try:
    from scripts.reversible_f17_addition import (
        ANCILLA_BASE as ADD_ANCILLA_BASE,
        X_BASE,
        Z_BASE,
        build_f17_modular_subtraction,
    )
    from scripts.reversible_f17_multiplication import (
        A_BASE,
        ADD_ANCILLA_BASE as MULT_ANCILLA_BASE,
        B_BASE,
        SCRATCH,
        Z_BASE as MULT_Z_BASE,
        build_f17_variable_multiply_accumulate,
    )
    from scripts.reversible_f17_modular_inverse import (
        TARGET_REG as INV_TARGET_REG,
        X_REG as INV_X_REG,
        TOTAL_QUBITS as INV_TOTAL_QUBITS,
        build_f17_modular_inverse_translation,
    )
    from scripts.toy_elliptic_curve import ToyCurve
except ModuleNotFoundError:
    # Direct execution places scripts/, not the repository root, on sys.path.
    from reversible_f17_addition import (
        ANCILLA_BASE as ADD_ANCILLA_BASE,
        X_BASE,
        Z_BASE,
        build_f17_modular_subtraction,
    )
    from reversible_f17_multiplication import (
        A_BASE,
        ADD_ANCILLA_BASE as MULT_ANCILLA_BASE,
        B_BASE,
        SCRATCH,
        Z_BASE as MULT_Z_BASE,
        build_f17_variable_multiply_accumulate,
    )
    from reversible_f17_modular_inverse import (
        TARGET_REG as INV_TARGET_REG,
        X_REG as INV_X_REG,
        TOTAL_QUBITS as INV_TOTAL_QUBITS,
        build_f17_modular_inverse_translation,
    )
    from toy_elliptic_curve import ToyCurve

FIELD = 17
X1 = 0
Y1 = 5
X2 = 10
Y2 = 15
OUT_X = 20
OUT_Y = 25
OUT_INFINITY = 30
DX = 31
DY = 36
INV_DX = 41
SLOPE = 46
SLOPE2 = 51
X3_TMP = 56
X1_MINUS_X3 = 61
Y3_TMP = 66
SQUARE_COPY = 71
MULT_ANCILLA = 76
INV_WORK = 80
TOTAL_QUBITS = INV_WORK + (INV_TOTAL_QUBITS - 10)
Gate = tuple[str, int] | tuple[str, int, int] | tuple[str, int, int, int]


@dataclass(frozen=True)
class ReversibleCircuit:
    gates: tuple[Gate, ...]
    qubit_count: int = TOTAL_QUBITS

    def inverse(self) -> "ReversibleCircuit":
        return ReversibleCircuit(tuple(reversed(self.gates)), self.qubit_count)

    def gate_counts(self) -> dict[str, int]:
        counts = Counter(gate[0] for gate in self.gates)
        return {name: counts.get(name, 0) for name in ("X", "CX", "CCX")}

    def apply_batch(self, states: list[int]) -> list[int]:
        if not states:
            return []
        limit = 1 << self.qubit_count
        if any(not isinstance(state, int) or state < 0 or state >= limit for state in states):
            raise ValueError("basis state is outside the circuit register")
        lane_mask = (1 << len(states)) - 1
        wires = [0] * self.qubit_count
        for lane, state in enumerate(states):
            lane_bit = 1 << lane
            for wire in range(self.qubit_count):
                if (state >> wire) & 1:
                    wires[wire] |= lane_bit
        for gate in self.gates:
            if gate[0] == "X":
                wires[gate[1]] ^= lane_mask
            elif gate[0] == "CX":
                _, control, target = gate
                wires[target] ^= wires[control]
            else:
                _, control_a, control_b, target = gate
                wires[target] ^= wires[control_a] & wires[control_b]
        outputs = [0] * len(states)
        for wire, lanes in enumerate(wires):
            while lanes:
                least = lanes & -lanes
                lane = least.bit_length() - 1
                outputs[lane] |= 1 << wire
                lanes ^= least
        return outputs


def _map_gate(gate: Gate, mapping: list[int]) -> Gate:
    if gate[0] == "X":
        return ("X", mapping[gate[1]])
    if gate[0] == "CX":
        return ("CX", mapping[gate[1]], mapping[gate[2]])
    return ("CCX", mapping[gate[1]], mapping[gate[2]], mapping[gate[3]])


def _addsub_block(gates: tuple[Gate, ...], addend: int, target: int) -> list[Gate]:
    mapping = [0] * 13
    for bit in range(5):
        mapping[X_BASE + bit] = addend + bit
        mapping[Z_BASE + bit] = target + bit
    for bit in range(3):
        mapping[ADD_ANCILLA_BASE + bit] = MULT_ANCILLA + bit
    return [_map_gate(gate, mapping) for gate in gates]


def _multiply_block(a_reg: int, b_reg: int, out_reg: int, *,
                    square: bool, gates: tuple[Gate, ...]) -> list[Gate]:
    mapping = [0] * 19
    for bit in range(5):
        mapping[A_BASE + bit] = a_reg + bit
        mapping[MULT_Z_BASE + bit] = out_reg + bit
        mapping[B_BASE + bit] = (SQUARE_COPY + bit) if square else (b_reg + bit)
    for bit in range(3):
        mapping[MULT_ANCILLA_BASE + bit] = MULT_ANCILLA + bit
    mapping[SCRATCH] = MULT_ANCILLA + 3
    block: list[Gate] = []
    if square:
        block.extend(("CX", a_reg + bit, SQUARE_COPY + bit) for bit in range(5))
    block.extend(_map_gate(gate, mapping) for gate in gates)
    if square:
        block.extend(("CX", a_reg + bit, SQUARE_COPY + bit) for bit in range(5))
    return block


def _inverse_block(gates: tuple[Gate, ...]) -> list[Gate]:
    mapping = [0] * INV_TOTAL_QUBITS
    for bit in range(5):
        mapping[INV_X_REG + bit] = DX + bit
        mapping[INV_TARGET_REG + bit] = INV_DX + bit
    for bit in range(10, INV_TOTAL_QUBITS):
        mapping[bit] = INV_WORK + bit - 10
    return [_map_gate(gate, mapping) for gate in gates]


def _pack_output_xor(out_x: int, out_y: int) -> list[Gate]:
    gates: list[Gate] = []
    for bit in range(5):
        gates.append(("CX", X3_TMP + bit, OUT_X + bit))
        gates.append(("CX", Y3_TMP + bit, OUT_Y + bit))
    return gates


def build_distinct_x_affine_addition() -> ReversibleCircuit:
    """Build the affine-addition XOR oracle restricted to distinct x coordinates."""
    subtraction = build_f17_modular_subtraction().gates
    adder = build_f17_variable_multiply_accumulate().gates
    inverse = build_f17_modular_inverse_translation().gates
    compute: list[Gate] = []

    # dx=x2-x1 and dy=y2-y1, while retaining the original point registers.
    compute.extend(("CX", X2 + bit, DX + bit) for bit in range(5))
    compute.extend(_addsub_block(subtraction, X1, DX))
    compute.extend(("CX", Y2 + bit, DY + bit) for bit in range(5))
    compute.extend(_addsub_block(subtraction, Y1, DY))

    # inv_dx = dx^-1; this circuit is used only under the x1 != x2 precondition.
    compute.extend(_inverse_block(inverse))

    # slope = dy * inv_dx; slope2 = slope^2.
    compute.extend(_multiply_block(DY, INV_DX, SLOPE, square=False, gates=adder))
    compute.extend(_multiply_block(SLOPE, SLOPE, SLOPE2, square=True, gates=adder))

    # x3 = slope^2 - x1 - x2.
    compute.extend(("CX", SLOPE2 + bit, X3_TMP + bit) for bit in range(5))
    compute.extend(_addsub_block(subtraction, X1, X3_TMP))
    compute.extend(_addsub_block(subtraction, X2, X3_TMP))

    # y3 = slope * (x1-x3) - y1.
    compute.extend(("CX", X1 + bit, X1_MINUS_X3 + bit) for bit in range(5))
    compute.extend(_addsub_block(subtraction, X3_TMP, X1_MINUS_X3))
    compute.extend(_multiply_block(SLOPE, X1_MINUS_X3, Y3_TMP, square=False, gates=adder))
    compute.extend(_addsub_block(subtraction, Y1, Y3_TMP))

    # Copy the computed affine point to the XOR target, then clean every work bit.
    output = _pack_output_xor(OUT_X, OUT_Y)
    return ReversibleCircuit(tuple(compute + output + list(reversed(compute))))


def pack_state(p: tuple[int, int], q: tuple[int, int],
               output_x: int = 0, output_y: int = 0, infinity: int = 0) -> int:
    values = (*p, *q)
    if any(not isinstance(v, int) or not 0 <= v < FIELD for v in values):
        raise ValueError("point coordinates must be canonical F17 elements")
    if not (0 <= output_x < 32 and 0 <= output_y < 32 and infinity in (0, 1)):
        raise ValueError("output registers do not fit their declared widths")
    return (
        p[0] | (p[1] << Y1) | (q[0] << X2) | (q[1] << Y2)
        | (output_x << OUT_X) | (output_y << OUT_Y) | (infinity << OUT_INFINITY)
    )


def unpack_state(state: int) -> tuple[tuple[int, int], tuple[int, int], tuple[int, int, int], int]:
    p = (state & 31, (state >> Y1) & 31)
    q = ((state >> X2) & 31, (state >> Y2) & 31)
    output = (
        (state >> OUT_X) & 31,
        (state >> OUT_Y) & 31,
        (state >> OUT_INFINITY) & 1,
    )
    input_mask = (1 << 20) - 1
    output_mask = ((1 << 5) - 1) << OUT_X | ((1 << 5) - 1) << OUT_Y | (1 << OUT_INFINITY)
    workspace = state & ~(input_mask | output_mask)
    return p, q, output, workspace


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    curve = ToyCurve(17, 1, 4)
    points = [
        (x, y)
        for x in range(FIELD)
        for y in range(FIELD)
        if curve.is_on_curve((x, y))
    ]
    cases = []
    patterns = ((0, 0, 0), (21, 10, 1), (31, 31, 0))
    for p in points:
        for q in points:
            if p[0] == q[0]:
                continue
            result = curve.add(p, q)
            if result is None:
                raise AssertionError("distinct-x addition cannot produce infinity")
            for output_x, output_y, infinity in patterns:
                cases.append((p, q, output_x, output_y, infinity,
                              pack_state(p, q, output_x, output_y, infinity), result))
    initial = [case[5] for case in cases]
    outputs = circuit.apply_batch(initial)
    for case, state in zip(cases, outputs):
        p, q, output, workspace = unpack_state(state)
        expected = (
            case[2] ^ case[6][0],
            case[3] ^ case[6][1],
            case[4],
        )
        if (p, q, output, workspace) != (case[0], case[1], expected, 0):
            raise AssertionError(
                f"distinct-x affine oracle mismatch P={case[0]}, Q={case[1]}: "
                f"got {(p, q, output, workspace)}, expected {(case[0], case[1], expected, 0)}"
            )
    restored = circuit.inverse().apply_batch(outputs)
    if restored != initial:
        raise AssertionError("full inverse failed to restore distinct-x oracle inputs")
    return {
        "classification": "gate-level reversible affine addition arithmetic on F17, distinct-x branch only",
        "curve": "y^2 = x^3 + x + 4 mod 17",
        "operation": "|P,Q,Z,0^88> -> |P,Q,Z XOR encode(P+Q),0^88>",
        "branch_precondition": "both points finite and x1 != x2",
        "arithmetic": "dx=x2-x1; dy=y2-y1; slope=dy*inv(dx); x3=slope^2-x1-x2; y3=slope*(x1-x3)-y1",
        "field_inverse": "Fermat x^15 inverse translation; dx is nonzero by precondition",
        "lookup_table_used": False,
        "distinct_x_point_pairs": len(points) * len(points) - sum(1 for p in points for q in points if p[0] == q[0]),
        "output_patterns_per_pair": len(patterns),
        "basis_cases_checked": len(cases),
        "full_inverse_cases": len(restored),
        "qubits": TOTAL_QUBITS,
        "clean_work_qubits": TOTAL_QUBITS - 31,
        "gate_counts": circuit.gate_counts(),
        "total_gates": len(circuit.gates),
        "all_work_qubits_zero": True,
        "all_input_points_preserved": True,
        "arbitrary_output_xor_patterns_checked": True,
        "scope_limit": "does not handle identity, equal-x inverse pairs, doubling, or order-two doubling; not secp256k1 or a Bitcoin key search",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = validate_circuit(build_distinct_x_affine_addition())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
