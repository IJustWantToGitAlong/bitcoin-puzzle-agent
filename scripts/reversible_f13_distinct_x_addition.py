"""Reversible F13 affine addition oracle on the distinct-x branch.

For finite points P,Q on y^2=x^3+2 over F13 with xP != xQ,
computes the affine sum into an arbitrary XOR output register and
uncomputes all arithmetic scratch. This is one branch only; exceptional
cases and branch selection remain separate work.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from scripts.reversible_f13_arithmetic import (
    ADD_A, ADD_Z, ADD_WORK, MUL_A, MUL_B, MUL_Z, MUL_WORK, MUL_SCRATCH,
    build_f13_modular_addition, build_f13_multiply_accumulate,
)
from scripts.reversible_f13_modular_inverse import (
    X_BASE as INV_X, OUT_BASE as INV_OUT, WORK_BASE as INV_WORK,
    build_f13_modular_inverse,
)
from scripts.toy_eisenstein_ring_qrom import point_add, curve_points

FIELD = 13
WIDTH = 4
X1, Y1, X2, Y2 = 0, 4, 8, 12
P_INFINITY, Q_INFINITY = 16, 17
OUT_X, OUT_Y, OUT_INFINITY = 18, 22, 26
DX, DY, INV_DX, SLOPE, SLOPE2 = 27, 31, 35, 39, 43
X3_TMP, X1_MINUS_X3, Y3_TMP = 47, 51, 55
SQUARE_COPY = 59
ARITH_WORK = 63
INV_WORK_BASE = 66
TOTAL_QUBITS = 89
Gate = tuple[str, int] | tuple[str, int, int] | tuple[str, int, int, int]


@dataclass(frozen=True)
class ReversibleCircuit:
    gates: tuple[Gate, ...]
    qubit_count: int = TOTAL_QUBITS

    def inverse(self):
        return ReversibleCircuit(tuple(reversed(self.gates)), self.qubit_count)

    def gate_counts(self):
        counts = Counter(g[0] for g in self.gates)
        return {k: counts.get(k, 0) for k in ("X", "CX", "CCX")}

    def apply_batch(self, states: list[int]) -> list[int]:
        if not states:
            return []
        if any(not isinstance(v, int) or v < 0 or v >= (1 << self.qubit_count) for v in states):
            raise ValueError("basis state outside F13 distinct-x register")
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
        out = [0] * len(states)
        for wire, lanes in enumerate(wires):
            while lanes:
                bit = lanes & -lanes
                out[bit.bit_length() - 1] |= 1 << wire
                lanes ^= bit
        return out


def _map_gate(g, mapping):
    if g[0] == "X":
        return ("X", mapping[g[1]])
    if g[0] == "CX":
        return ("CX", mapping[g[1]], mapping[g[2]])
    return ("CCX", mapping[g[1]], mapping[g[2]], mapping[g[3]])


def _mapped_addsub(addend: int, target: int, subtract: bool = False) -> list[Gate]:
    base = build_f13_modular_addition()
    gates = tuple(reversed(base.gates)) if subtract else base.gates
    mapping = [0] * base.qubit_count
    for bit in range(WIDTH):
        mapping[ADD_A + bit] = addend + bit
        mapping[ADD_Z + bit] = target + bit
    mapping[ADD_WORK] = ARITH_WORK
    mapping[ADD_WORK + 1] = ARITH_WORK + 1
    return [_map_gate(g, mapping) for g in gates]


def _mapped_mac(a_reg: int, b_reg: int, out_reg: int) -> list[Gate]:
    primitive = build_f13_multiply_accumulate()
    mapping = [0] * primitive.qubit_count
    for bit in range(WIDTH):
        mapping[MUL_A + bit] = a_reg + bit
        mapping[MUL_Z + bit] = out_reg + bit
        mapping[MUL_B + bit] = b_reg + bit
    for bit in range(3):
        mapping[MUL_WORK + bit] = ARITH_WORK + bit
    mapping[MUL_SCRATCH] = ARITH_WORK + 3
    return [_map_gate(g, mapping) for g in primitive.gates]


def _mapped_inverse() -> list[Gate]:
    primitive = build_f13_modular_inverse()
    mapping = [0] * primitive.qubit_count
    for bit in range(WIDTH):
        mapping[INV_X + bit] = DX + bit
        mapping[INV_OUT + bit] = INV_DX + bit
    for bit in range(8, primitive.qubit_count):
        mapping[bit] = INV_WORK_BASE + bit - 8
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


def build_f13_distinct_x_addition() -> ReversibleCircuit:
    """Build |P,Q,Z,0^...> -> |P,Q,Z XOR (P+Q),0^...> for xP != xQ."""
    compute: list[Gate] = []
    # dx=x2-x1 and dy=y2-y1.
    compute.extend(("CX", X2 + i, DX + i) for i in range(WIDTH))
    compute.extend(_mapped_addsub(X1, DX, subtract=True))
    compute.extend(("CX", Y2 + i, DY + i) for i in range(WIDTH))
    compute.extend(_mapped_addsub(Y1, DY, subtract=True))
    # inv_dx, slope=dy/dx, slope2=slope^2.
    compute.extend(_mapped_inverse())
    compute.extend(_multiply(DY, INV_DX, SLOPE))
    compute.extend(_multiply(SLOPE, SLOPE, SLOPE2, square=True))
    # x3=slope^2-x1-x2.
    compute.extend(("CX", SLOPE2 + i, X3_TMP + i) for i in range(WIDTH))
    compute.extend(_mapped_addsub(X1, X3_TMP, subtract=True))
    compute.extend(_mapped_addsub(X2, X3_TMP, subtract=True))
    # y3=slope*(x1-x3)-y1.
    compute.extend(("CX", X1 + i, X1_MINUS_X3 + i) for i in range(WIDTH))
    compute.extend(_mapped_addsub(X3_TMP, X1_MINUS_X3, subtract=True))
    compute.extend(_multiply(SLOPE, X1_MINUS_X3, Y3_TMP))
    compute.extend(_mapped_addsub(Y1, Y3_TMP, subtract=True))
    copy: list[Gate] = []
    for i in range(WIDTH):
        copy.extend((("CX", X3_TMP + i, OUT_X + i), ("CX", Y3_TMP + i, OUT_Y + i)))
    return ReversibleCircuit(tuple(compute + copy + list(reversed(compute))))


def pack_state(p, q, output_x: int = 0, output_y: int = 0, output_infinity: int = 0) -> int:
    for point in (p, q):
        if point is not None and (len(point) != 2 or any(not isinstance(v, int) or not 0 <= v < FIELD for v in point)):
            raise ValueError("finite coordinates must be canonical F13 values")
    if not (0 <= output_x < 16 and 0 <= output_y < 16 and output_infinity in (0, 1)):
        raise ValueError("output pattern outside F13 output registers")
    px, py = (0, 0) if p is None else p
    qx, qy = (0, 0) if q is None else q
    return (px | (py << Y1) | (qx << X2) | (qy << Y2)
            | (int(p is None) << P_INFINITY) | (int(q is None) << Q_INFINITY)
            | (output_x << OUT_X) | (output_y << OUT_Y)
            | (output_infinity << OUT_INFINITY))


def unpack_state(state: int):
    p_inf, q_inf = (state >> P_INFINITY) & 1, (state >> Q_INFINITY) & 1
    p = None if p_inf else (state & 15, (state >> Y1) & 15)
    q = None if q_inf else ((state >> X2) & 15, (state >> Y2) & 15)
    output = ((state >> OUT_X) & 15, (state >> OUT_Y) & 15, (state >> OUT_INFINITY) & 1)
    used = ((1 << 18) - 1) | (15 << OUT_X) | (15 << OUT_Y) | (1 << OUT_INFINITY)
    return p, q, output, state & ~used


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    cfg = {"field_prime": 13, "curve_b": 2}
    group = curve_points(13, 2)
    patterns = ((0, 0, 0), (9, 6, 1), (15, 15, 0))
    cases = []
    for p in group:
        if p is None:
            continue
        for q in group:
            if q is None or p[0] == q[0]:
                continue
            result = point_add(p, q, 13, 2)
            if result is None:
                raise AssertionError("distinct-x addition cannot produce infinity")
            for ox, oy, oi in patterns:
                cases.append((p, q, ox, oy, oi, result, pack_state(p, q, ox, oy, oi)))
    inputs = [c[6] for c in cases]
    outputs = circuit.apply_batch(inputs)
    for case, state in zip(cases, outputs):
        p, q, output, workspace = unpack_state(state)
        expected = (case[2] ^ case[5][0], case[3] ^ case[5][1], case[4])
        if (p, q, output, workspace) != (case[0], case[1], expected, 0):
            raise AssertionError(f"F13 distinct-x mismatch P={case[0]} Q={case[1]}: got={(p,q,output,workspace)}, expected={(case[0],case[1],expected,0)}")
    restored = circuit.inverse().apply_batch(outputs)
    if restored != inputs:
        raise AssertionError("full inverse did not restore every distinct-x basis input")
    return {
        "classification": "reversible F13 distinct-x affine point-addition XOR oracle",
        "curve": "y^2 = x^3 + 2 mod 13",
        "branch_precondition": "both points finite and xP != xQ",
        "basis_cases_checked": len(cases),
        "ordered_distinct_x_pairs": len(cases) // len(patterns),
        "output_patterns_per_pair": len(patterns),
        "full_inverse_cases": len(restored),
        "qubits": circuit.qubit_count,
        "gate_counts": circuit.gate_counts(),
        "total_gates": len(circuit.gates),
        "all_workspace_zero": True,
        "all_input_points_preserved": True,
        "arbitrary_output_xor_patterns_checked": True,
        "lookup_table_used": False,
        "gate_alphabet": ["X", "CX", "CCX"],
        "phase_gates": 0,
        "scope_limit": "distinct-x branch only; no doubling, inverse-pair, identity, or selector composition",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(validate_circuit(build_f13_distinct_x_addition()), indent=2, sort_keys=True))
