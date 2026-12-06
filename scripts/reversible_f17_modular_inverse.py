"""Gate-level reversible F17 modular-inverse translation by Fermat exponentiation.

For prime 17, x^-1 = x^15 for nonzero x.  This circuit implements
|x,z,0...0> -> |x,z + inv17(x),0...0> (mod 17), with inv17(0)=0.
It uses the existing gate-level variable multiply-accumulate circuit to build
x^2, x^4, x^8, x^3, x^7, x^15, adds x^15 to z, then uncomputes every
intermediate register.  No inversion lookup table is used.

This is a small-field correctness prototype, not a secp256k1 circuit.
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
        build_f17_modular_addition,
    )
    from scripts.reversible_f17_multiplication import (
        A_BASE,
        ADD_ANCILLA_BASE as MULT_ANCILLA_BASE,
        B_BASE,
        SCRATCH,
        Z_BASE as MULT_Z_BASE,
        build_f17_variable_multiply_accumulate,
    )
except ModuleNotFoundError:
    # Direct execution places scripts/, not the repository root, on sys.path.
    from reversible_f17_addition import (
        ANCILLA_BASE as ADD_ANCILLA_BASE,
        X_BASE,
        Z_BASE,
        build_f17_modular_addition,
    )
    from reversible_f17_multiplication import (
        A_BASE,
        ADD_ANCILLA_BASE as MULT_ANCILLA_BASE,
        B_BASE,
        SCRATCH,
        Z_BASE as MULT_Z_BASE,
        build_f17_variable_multiply_accumulate,
    )

FIELD = 17
X_REG = 0
TARGET_REG = 5
P2_REG = 10
P4_REG = 15
P8_REG = 20
P3_REG = 25
P7_REG = 30
P15_REG = 35
COPY_REG = 40
ANCILLA_REG = 45
TOTAL_QUBITS = 49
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


def _mapped_gate(gate: Gate, mapping: list[int]) -> Gate:
    if gate[0] == "X":
        return ("X", mapping[gate[1]])
    if gate[0] == "CX":
        return ("CX", mapping[gate[1]], mapping[gate[2]])
    return ("CCX", mapping[gate[1]], mapping[gate[2]], mapping[gate[3]])


def _multiply_block(a_reg: int, b_reg: int, out_reg: int, *, square: bool,
                    multiplier_gates: tuple[Gate, ...]) -> list[Gate]:
    anc = list(range(ANCILLA_REG, ANCILLA_REG + 4))
    mapping = [0] * 19
    for bit in range(5):
        mapping[A_BASE + bit] = a_reg + bit
        mapping[MULT_Z_BASE + bit] = out_reg + bit
        mapping[B_BASE + bit] = b_reg + bit
    for bit in range(3):
        mapping[MULT_ANCILLA_BASE + bit] = anc[bit]
    mapping[SCRATCH] = anc[3]
    block: list[Gate] = []
    if square:
        for bit in range(5):
            block.append(("CX", a_reg + bit, COPY_REG + bit))
        for gate in multiplier_gates:
            block.append(_mapped_gate(gate, mapping))
        for bit in range(5):
            block.append(("CX", a_reg + bit, COPY_REG + bit))
    else:
        for gate in multiplier_gates:
            block.append(_mapped_gate(gate, mapping))
    return block


def _addition_block(addition_gates: tuple[Gate, ...], addend_reg: int,
                    target_reg: int) -> list[Gate]:
    mapping = [0] * 13
    for bit in range(5):
        mapping[X_BASE + bit] = addend_reg + bit
        mapping[Z_BASE + bit] = target_reg + bit
    for bit in range(3):
        mapping[ADD_ANCILLA_BASE + bit] = ANCILLA_REG + bit
    return [_mapped_gate(gate, mapping) for gate in addition_gates]


def build_f17_modular_inverse_translation() -> ReversibleCircuit:
    """Build |x,z,0^39> -> |x,z+x^-1 mod 17,0^39>, defining inv(0)=0."""
    multiplier = build_f17_variable_multiply_accumulate()
    adder = build_f17_modular_addition()
    products = [
        (X_REG, X_REG, P2_REG, True),       # x^2
        (P2_REG, P2_REG, P4_REG, True),     # x^4
        (P4_REG, P4_REG, P8_REG, True),     # x^8
        (X_REG, P2_REG, P3_REG, False),     # x^3
        (P3_REG, P4_REG, P7_REG, False),    # x^7
        (P7_REG, P8_REG, P15_REG, False),   # x^15
    ]
    compute: list[Gate] = []
    for a_reg, b_reg, out_reg, square in products:
        compute.extend(_multiply_block(
            a_reg, b_reg, out_reg, square=square,
            multiplier_gates=multiplier.gates,
        ))
    add = _addition_block(adder.gates, P15_REG, TARGET_REG)
    # Reverse the complete exponentiation network after the target update.
    # This clears all six power registers, the copy register, and work ancillas.
    return ReversibleCircuit(tuple(compute + add + list(reversed(compute))))


def pack_state(x: int, target: int) -> int:
    if not (0 <= x < 32 and 0 <= target < 32):
        raise ValueError("register value does not fit its five-bit width")
    return x | (target << TARGET_REG)


def unpack_state(state: int) -> tuple[int, int, int]:
    x = state & 0b11111
    target = (state >> TARGET_REG) & 0b11111
    workspace = state & ~((0b11111) | (0b11111 << TARGET_REG))
    return x, target, workspace


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    cases = [(x, z, pack_state(x, z)) for x in range(FIELD) for z in range(FIELD)]
    initial_states = [state for _, _, state in cases]
    outputs = circuit.apply_batch(initial_states)
    for (x, z, _), output in zip(cases, outputs):
        got_x, got_z, workspace = unpack_state(output)
        inverse = pow(x, FIELD - 2, FIELD) if x else 0
        expected = (z + inverse) % FIELD
        if (got_x, got_z, workspace) != (x, expected, 0):
            raise AssertionError(
                f"inverse translation mismatch x={x}, z={z}: "
                f"got {(got_x, got_z, workspace)}, expected {(x, expected, 0)}"
            )
    restored = circuit.inverse().apply_batch(outputs)
    if restored != initial_states:
        raise AssertionError("full inverse circuit did not restore every input basis state")
    return {
        "classification": "gate-level reversible F17 modular-inverse translation; toy arithmetic only",
        "operation": "|x,z,0^39> -> |x,z+inv17(x) mod 17,0^39>",
        "zero_input_policy": "inv17(0)=0; zero translates target by zero",
        "method": "Fermat exponent x^15 via six reversible variable multiply-accumulate blocks; modular add; reverse all exponentiation blocks",
        "precomputed_inverse_table": False,
        "field_elements_checked": FIELD,
        "exhaustive_input_pairs": len(cases),
        "full_circuit_inverse_cases": len(restored),
        "qubits": TOTAL_QUBITS,
        "clean_work_qubits": TOTAL_QUBITS - 10,
        "gate_counts": circuit.gate_counts(),
        "total_gates": len(circuit.gates),
        "all_intermediate_registers_uncomputed": True,
        "all_work_ancillas_zero": True,
        "scope_limit": "not an affine point-addition circuit, not secp256k1, not a Bitcoin key search",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = validate_circuit(build_f17_modular_inverse_translation())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
