"""Reversible F13 modular inverse XOR oracle built from arithmetic MAC blocks.

For canonical x,z in F_13, implements |x,z,0^...> -> |x,z+inv(x) mod 13,0^...>,
with inv(0)=0 as a totalized convention. The final update is modular addition, Powers are computed by reversible
multiply-accumulate blocks, copied into the output, then uncomputed. No
lookup table is used. This is an arithmetic primitive, not yet an affine
elliptic-curve point adder.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from scripts.reversible_f13_arithmetic import (
    ADD_A, ADD_QUBITS, ADD_WORK, ADD_Z,
    MUL_A, MUL_B, MUL_QUBITS, MUL_SCRATCH, MUL_WORK, MUL_Z,
    build_f13_modular_addition, build_f13_multiply_accumulate,
)

FIELD = 13
WIDTH = 4
X_BASE = 0
OUT_BASE = 4
R2_BASE = 8
R4_BASE = 12
R8_BASE = 16
R10_BASE = 20
R11_BASE = 24
WORK_BASE = 28
TOTAL_QUBITS = 31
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
        if any(not isinstance(s, int) or s < 0 or s >= (1 << self.qubit_count)
               for s in states):
            raise ValueError("basis state outside F13 inverse register")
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
                _, control, target = gate
                wires[target] ^= wires[control]
            else:
                _, ca, cb, target = gate
                wires[target] ^= wires[ca] & wires[cb]
        result = [0] * len(states)
        for wire, lanes in enumerate(wires):
            while lanes:
                bit = lanes & -lanes
                result[bit.bit_length() - 1] |= 1 << wire
                lanes ^= bit
        return result


def _mapped_mac_gates(a_base: int, b_base: int, z_base: int) -> tuple[Gate, ...]:
    """Map one |a,b,z> -> |a,b,z+a*b> MAC into global F13 registers."""
    primitive = build_f13_multiply_accumulate()
    mapping = {
        **{MUL_A + i: a_base + i for i in range(WIDTH)},
        **{MUL_Z + i: z_base + i for i in range(WIDTH)},
        **{MUL_B + i: b_base + i for i in range(WIDTH)},
        **{MUL_WORK + i: WORK_BASE + i for i in range(3)},
    }
    mapped = []
    for gate in primitive.gates:
        if gate[0] == "X":
            mapped.append(("X", mapping[gate[1]]))
        elif gate[0] == "CX":
            mapped.append(("CX", mapping[gate[1]], mapping[gate[2]]))
        else:
            mapped.append(("CCX", mapping[gate[1]], mapping[gate[2]], mapping[gate[3]]))
    return tuple(mapped)


def _mapped_modular_addition_gates(addend_base: int, accumulator_base: int) -> tuple[Gate, ...]:
    primitive = build_f13_modular_addition()
    mapping = {
        **{ADD_A + i: addend_base + i for i in range(WIDTH)},
        **{ADD_Z + i: accumulator_base + i for i in range(WIDTH)},
        **{ADD_WORK + i: WORK_BASE + i for i in range(2)},
    }
    mapped = []
    for gate in primitive.gates:
        if gate[0] == "X":
            mapped.append(("X", mapping[gate[1]]))
        elif gate[0] == "CX":
            mapped.append(("CX", mapping[gate[1]], mapping[gate[2]]))
        else:
            mapped.append(("CCX", mapping[gate[1]], mapping[gate[2]], mapping[gate[3]]))
    return tuple(mapped)


def build_f13_modular_inverse() -> ReversibleCircuit:
    """Build |x,z> -> |x,z+inv(x) mod 13> using x^11 and Fermat's theorem."""
    # x^2, x^4, x^8, x^10, x^11. For x=0 the same network returns zero.
    stages = (
        (X_BASE, X_BASE, R2_BASE),
        (R2_BASE, R2_BASE, R4_BASE),
        (R4_BASE, R4_BASE, R8_BASE),
        (R8_BASE, R2_BASE, R10_BASE),
        (R10_BASE, X_BASE, R11_BASE),
    )
    forward = tuple(g for a, b, z in stages for g in _mapped_mac_gates(a, b, z))
    add_inverse_to_output = _mapped_modular_addition_gates(R11_BASE, OUT_BASE)
    inverse = tuple(reversed(forward))
    return ReversibleCircuit(forward + add_inverse_to_output + inverse)


def pack_state(x: int, output: int = 0) -> int:
    if not (0 <= x < FIELD and 0 <= output < FIELD):
        raise ValueError("x and output must be canonical F13 elements")
    return x | (output << OUT_BASE)


def unpack_state(state: int) -> tuple[int, int, int]:
    x = state & 15
    output = (state >> OUT_BASE) & 15
    workspace = state >> R2_BASE
    return x, output, workspace


def validate_inverse() -> dict[str, object]:
    circuit = build_f13_modular_inverse()
    inputs = [pack_state(x, out) for x in range(FIELD) for out in range(FIELD)]
    outputs = circuit.apply_batch(inputs)
    for x in range(FIELD):
        inverse_x = 0 if x == 0 else pow(x, -1, FIELD)
        for out in range(FIELD):
            index = x * FIELD + out
            got_x, got_out, workspace = unpack_state(outputs[index])
            expected = (out + inverse_x) % FIELD
            if (got_x, got_out, workspace) != (x, expected, 0):
                raise AssertionError(
                    f"F13 inverse mismatch x={x}, out={out}: "
                    f"got {(got_x, got_out, workspace)}, expected {(x, expected, 0)}"
                )
    restored = circuit.inverse().apply_batch(outputs)
    if restored != inputs:
        raise AssertionError("inverse circuit did not restore all inputs")
    return {
        "classification": "reversible F13 modular-inverse XOR translation",
        "field": "F_13",
        "operation": "|x,z,0^23> -> |x,z+inv(x) mod 13,0^23>",
        "zero_convention": "inv(0)=0; totalized only for a reversible toy primitive",
        "basis_cases_checked": len(inputs),
        "full_inverse_cases": len(restored),
        "all_inputs_preserved": True,
        "all_workspace_zero": True,
        "all_output_patterns_correct": True,
        "full_inverse_restores_all_inputs": True,
        "lookup_table_used": False,
        "construction": "five reversible multiply-accumulate stages for x^2,x^4,x^8,x^10,x^11; modularly add result to output; reverse all stages",
        "qubits": circuit.qubit_count,
        "gate_counts": circuit.gate_counts(),
        "total_gates": len(circuit.gates),
        "gate_alphabet": ["X", "CX", "CCX"],
        "phase_gates": 0,
        "scope_limit": "F13 inverse primitive only; not yet affine point addition or phase-integrated Eisenstein accumulator",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(validate_inverse(), indent=2, sort_keys=True))
