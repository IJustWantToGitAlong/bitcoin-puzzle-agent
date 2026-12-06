"""Exact reversible exceptional branch: doubling the F17 order-two point.

For y^2=x^3+x+4 mod 17, the unique affine point with y=0 is (3,0).
Its double is the point at infinity. This circuit toggles the output infinity
flag iff the input is exactly (3,0), preserving all coordinates and cleaning
its comparator ancillas. It uses a reversible equality predicate, not a
point-output lookup table.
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
X_REG = 0
Y_REG = 5
OUT_X = 10
OUT_Y = 15
OUT_INFINITY = 20
ANCILLA_BASE = 21
ANCILLA_COUNT = 8
TOTAL_QUBITS = ANCILLA_BASE + ANCILLA_COUNT
CONTROLS = tuple(range(X_REG, X_REG + 5)) + tuple(range(Y_REG, Y_REG + 5))
ZERO_CONTROLS = (X_REG + 2, X_REG + 3, X_REG + 4,
                 Y_REG, Y_REG + 1, Y_REG + 2, Y_REG + 3, Y_REG + 4)
ONE_CONTROLS = (X_REG, X_REG + 1)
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


def build_order_two_doubling() -> ReversibleCircuit:
    gates: list[Gate] = []
    # Convert equality-to-zero controls into positive controls.
    gates.extend(("X", wire) for wire in ZERO_CONTROLS)
    # Eight clean ancillas accumulate the conjunction of the ten input bits.
    for i in range(ANCILLA_COUNT):
        left = ONE_CONTROLS[0] if i == 0 else ANCILLA_BASE + i - 1
        right = ONE_CONTROLS[1] if i == 0 else CONTROLS[i + 1]
        gates.append(("CCX", left, right, ANCILLA_BASE + i))
    # The final control is y4; toggle infinity only for the exact point (3,0).
    gates.append(("CCX", ANCILLA_BASE + ANCILLA_COUNT - 1, CONTROLS[-1], OUT_INFINITY))
    gates.extend(reversed(gates[8:-1]))  # uncompute the eight conjunctions
    gates.extend(("X", wire) for wire in reversed(ZERO_CONTROLS))
    return ReversibleCircuit(tuple(gates))


def pack_state(point: tuple[int, int], output_x: int = 0,
               output_y: int = 0, infinity: int = 0) -> int:
    x, y = point
    if not (0 <= x < FIELD and 0 <= y < FIELD):
        raise ValueError("coordinates must be canonical F17 elements")
    if not (0 <= output_x < 32 and 0 <= output_y < 32 and infinity in (0, 1)):
        raise ValueError("output does not fit its register")
    return x | (y << Y_REG) | (output_x << OUT_X) | (output_y << OUT_Y) | (infinity << OUT_INFINITY)


def unpack_state(state: int) -> tuple[tuple[int, int], tuple[int, int, int], int]:
    point = (state & 31, (state >> Y_REG) & 31)
    output = ((state >> OUT_X) & 31, (state >> OUT_Y) & 31, (state >> OUT_INFINITY) & 1)
    input_mask = 31 | (31 << Y_REG)
    output_mask = (31 << OUT_X) | (31 << OUT_Y) | (1 << OUT_INFINITY)
    return point, output, state & ~(input_mask | output_mask)


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    curve = ToyCurve(17, 1, 4)
    points = [(x, y) for x in range(FIELD) for y in range(FIELD) if curve.is_on_curve((x, y))]
    patterns = ((0, 0, 0), (21, 10, 1), (31, 31, 0))
    cases = []
    for point in points:
        result = curve.add(point, point)
        expected_infinity = int(result is None)
        if expected_infinity != int(point == (3, 0)):
            raise AssertionError("unexpected order-two point classification")
        for ox, oy, inf in patterns:
            cases.append((point, ox, oy, inf, expected_infinity, pack_state(point, ox, oy, inf)))
    initial = [case[5] for case in cases]
    outputs = circuit.apply_batch(initial)
    for case, state in zip(cases, outputs):
        point, output, workspace = unpack_state(state)
        expected = (case[1], case[2], case[3] ^ case[4])
        if (point, output, workspace) != (case[0], expected, 0):
            raise AssertionError(f"order-two branch mismatch {case[0]}: {(point, output, workspace)} != {(case[0], expected, 0)}")
    restored = circuit.inverse().apply_batch(outputs)
    if restored != initial:
        raise AssertionError("inverse failed to restore order-two branch inputs")
    return {
        "classification": "exact reversible F17 order-two doubling exceptional branch",
        "curve": "y^2 = x^3 + x + 4 mod 17",
        "exceptional_point": [3, 0],
        "result": "point at infinity",
        "operation": "|P,Z,0^8> -> |P,Z XOR (0,0,1 iff P=(3,0)),0^8>",
        "affine_points_checked": len(points),
        "output_patterns_per_point": len(patterns),
        "basis_cases_checked": len(cases),
        "full_inverse_cases": len(restored),
        "qubits": TOTAL_QUBITS,
        "clean_work_qubits": ANCILLA_COUNT,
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
    report = validate_circuit(build_order_two_doubling())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
