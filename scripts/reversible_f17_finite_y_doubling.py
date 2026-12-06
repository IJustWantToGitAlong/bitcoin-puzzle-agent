"""Gate-level reversible arithmetic for the ordinary F17 point-doubling branch.

Restricted domain: finite P=(x,y) on y^2=x^3+x+4 mod 17 with y != 0.
Implements |P,Z,0^108> -> |P,Z XOR encode(2P),0^108> using only
the existing reversible F17 add, multiply-accumulate, and Fermat-inverse
circuits. No point-output lookup table is used. The y=0 order-two point,
identity, and other exceptional branches are intentionally excluded.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from scripts.reversible_f17_addition import build_f17_modular_addition, build_f17_modular_subtraction
    from scripts.reversible_f17_multiplication import build_f17_variable_multiply_accumulate
    from scripts.reversible_f17_modular_inverse import build_f17_modular_inverse_translation
    from scripts.reversible_f17_distinct_x_addition import (
        ReversibleCircuit, TOTAL_QUBITS, X1, Y1, OUT_X, OUT_Y, OUT_INFINITY,
        DX, DY, INV_DX, SLOPE, SLOPE2, X3_TMP, X1_MINUS_X3, Y3_TMP,
        SQUARE_COPY, MULT_ANCILLA, INV_WORK,
        _addsub_block, _multiply_block, _inverse_block,
    )
    from scripts.toy_elliptic_curve import ToyCurve
except ModuleNotFoundError:
    from reversible_f17_addition import build_f17_modular_addition, build_f17_modular_subtraction
    from reversible_f17_multiplication import build_f17_variable_multiply_accumulate
    from reversible_f17_modular_inverse import build_f17_modular_inverse_translation
    from reversible_f17_distinct_x_addition import (
        ReversibleCircuit, TOTAL_QUBITS, X1, Y1, OUT_X, OUT_Y, OUT_INFINITY,
        DX, DY, INV_DX, SLOPE, SLOPE2, X3_TMP, X1_MINUS_X3, Y3_TMP,
        SQUARE_COPY, MULT_ANCILLA, INV_WORK,
        _addsub_block, _multiply_block, _inverse_block,
    )
    from toy_elliptic_curve import ToyCurve

FIELD = 17
Gate = tuple[str, int] | tuple[str, int, int] | tuple[str, int, int, int]


def build_finite_y_doubling() -> ReversibleCircuit:
    """Build the ordinary doubling branch, restricted to finite points y != 0."""
    addition = build_f17_modular_addition().gates
    subtraction = build_f17_modular_subtraction().gates
    multiplier = build_f17_variable_multiply_accumulate().gates
    inverse = build_f17_modular_inverse_translation().gates
    compute: list[Gate] = []

    # dx = 2*y. The y != 0 branch precondition guarantees invertibility.
    compute.extend(("CX", Y1 + bit, DX + bit) for bit in range(5))
    compute.extend(_addsub_block(addition, Y1, DX))

    # dy = 3*x^2 + 1. First compute x^2, accumulate it three times, add 1.
    x_squared = _multiply_block(X1, X1, SLOPE2, square=True, gates=multiplier)
    compute.extend(x_squared)
    compute.extend(("CX", SLOPE2 + bit, DY + bit) for bit in range(5))
    compute.extend(_addsub_block(addition, SLOPE2, DY))
    compute.extend(_addsub_block(addition, SLOPE2, DY))
    compute.append(("X", SQUARE_COPY))
    compute.extend(_addsub_block(addition, SQUARE_COPY, DY))
    compute.append(("X", SQUARE_COPY))
    # Clear x^2 before reusing SLOPE2 for slope^2.
    compute.extend(reversed(x_squared))

    # slope = (3*x^2+1)/(2*y).
    compute.extend(_inverse_block(inverse))
    compute.extend(_multiply_block(DY, INV_DX, SLOPE, square=False, gates=multiplier))
    compute.extend(_multiply_block(SLOPE, SLOPE, SLOPE2, square=True, gates=multiplier))

    # x3 = slope^2 - 2*x.
    compute.extend(("CX", SLOPE2 + bit, X3_TMP + bit) for bit in range(5))
    compute.extend(_addsub_block(subtraction, X1, X3_TMP))
    compute.extend(_addsub_block(subtraction, X1, X3_TMP))

    # y3 = slope*(x-x3)-y.
    compute.extend(("CX", X1 + bit, X1_MINUS_X3 + bit) for bit in range(5))
    compute.extend(_addsub_block(subtraction, X3_TMP, X1_MINUS_X3))
    compute.extend(_multiply_block(SLOPE, X1_MINUS_X3, Y3_TMP, square=False, gates=multiplier))
    compute.extend(_addsub_block(subtraction, Y1, Y3_TMP))

    output: list[Gate] = []
    for bit in range(5):
        output.append(("CX", X3_TMP + bit, OUT_X + bit))
        output.append(("CX", Y3_TMP + bit, OUT_Y + bit))
    return ReversibleCircuit(tuple(compute + output + list(reversed(compute))), TOTAL_QUBITS)


def pack_state(point: tuple[int, int], output_x: int = 0,
               output_y: int = 0, infinity: int = 0) -> int:
    x, y = point
    if not (0 <= x < FIELD and 0 <= y < FIELD):
        raise ValueError("point coordinates must be canonical F17 elements")
    if not (0 <= output_x < 32 and 0 <= output_y < 32 and infinity in (0, 1)):
        raise ValueError("output register does not fit its declared width")
    return x | (y << Y1) | (output_x << OUT_X) | (output_y << OUT_Y) | (infinity << OUT_INFINITY)


def unpack_state(state: int) -> tuple[tuple[int, int], tuple[int, int, int], int]:
    point = (state & 31, (state >> Y1) & 31)
    output = ((state >> OUT_X) & 31, (state >> OUT_Y) & 31, (state >> OUT_INFINITY) & 1)
    input_mask = ((1 << 5) - 1) | (((1 << 5) - 1) << Y1)
    output_mask = (((1 << 5) - 1) << OUT_X) | (((1 << 5) - 1) << OUT_Y) | (1 << OUT_INFINITY)
    workspace = state & ~(input_mask | output_mask)
    return point, output, workspace


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    curve = ToyCurve(17, 1, 4)
    points = [(x, y) for x in range(FIELD) for y in range(FIELD)
              if curve.is_on_curve((x, y)) and y != 0]
    patterns = ((0, 0, 0), (21, 10, 1), (31, 31, 0))
    cases = []
    for point in points:
        result = curve.add(point, point)
        if result is None:
            raise AssertionError("y != 0 doubling must remain finite")
        for ox, oy, inf in patterns:
            cases.append((point, ox, oy, inf, pack_state(point, ox, oy, inf), result))
    initial = [case[4] for case in cases]
    outputs = circuit.apply_batch(initial)
    for case, state in zip(cases, outputs):
        point, output, workspace = unpack_state(state)
        expected = (case[1] ^ case[5][0], case[2] ^ case[5][1], case[3])
        if (point, output, workspace) != (case[0], expected, 0):
            raise AssertionError(f"doubling mismatch P={case[0]} got={(point, output, workspace)} expected={(case[0], expected, 0)}")
    restored = circuit.inverse().apply_batch(outputs)
    if restored != initial:
        raise AssertionError("full inverse failed to restore all doubling inputs")
    return {
        "classification": "gate-level reversible F17 affine point-doubling arithmetic; finite y != 0 branch only",
        "curve": "y^2 = x^3 + x + 4 mod 17",
        "operation": "|P,Z,0^108> -> |P,Z XOR encode(2P),0^108>",
        "branch_precondition": "P finite and y != 0",
        "arithmetic": "slope=(3*x^2+1)/(2*y); x3=slope^2-2*x; y3=slope*(x-x3)-y",
        "lookup_table_used": False,
        "points_checked": len(points),
        "output_patterns_per_point": len(patterns),
        "basis_cases_checked": len(cases),
        "full_inverse_cases": len(restored),
        "qubits": TOTAL_QUBITS,
        "clean_work_qubits": TOTAL_QUBITS - 11,
        "gate_counts": circuit.gate_counts(),
        "total_gates": len(circuit.gates),
        "all_work_qubits_zero": True,
        "all_input_points_preserved": True,
        "arbitrary_output_xor_patterns_checked": True,
        "scope_limit": "does not handle identity or y=0 order-two doubling; not secp256k1 or a Bitcoin key search",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = validate_circuit(build_finite_y_doubling())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
