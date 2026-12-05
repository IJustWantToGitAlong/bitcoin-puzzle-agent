"""Gate-level reversible variable F17 multiplication using controlled adders.

Implements |a,b,z,0^4> -> |a,b,z+a*b mod 17,0^4> for valid a,b,z in F17.
The binary multiplier bits control constant-weighted repeated additions.
Every controlled X/CCX is decomposed into X and CCX using one clean scratch
ancilla. This is a correctness prototype, not an efficient circuit.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

try:
    from scripts.reversible_f17_addition import build_f17_modular_addition
except ModuleNotFoundError:
    # Direct execution places the scripts directory, not the repository root, on sys.path.
    from reversible_f17_addition import build_f17_modular_addition

A_BASE = 0
Z_BASE = 5
ADD_ANCILLA_BASE = 10
SCRATCH = 13
B_BASE = 14
TOTAL_QUBITS = 19
ADD_ANCILLA_COUNT = 3
TOTAL_CLEAN_ANCILLAS = 4
Gate = tuple[str, int] | tuple[str, int, int, int]


@dataclass(frozen=True)
class ReversibleCircuit:
    gates: tuple[Gate, ...]
    qubit_count: int = TOTAL_QUBITS

    def inverse(self) -> "ReversibleCircuit":
        return ReversibleCircuit(tuple(reversed(self.gates)), self.qubit_count)

    def gate_counts(self) -> dict[str, int]:
        counts = Counter(gate[0] for gate in self.gates)
        return {name: counts.get(name, 0) for name in ("X", "CCX")}

    def apply_batch(self, states: list[int]) -> list[int]:
        """Apply the gate network to many basis states using bit-sliced simulation."""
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


def pack_state(a: int, b: int, z: int = 0, ancillas: int = 0) -> int:
    if not (0 <= a < 32 and 0 <= b < 32 and 0 <= z < 32 and 0 <= ancillas < 16):
        raise ValueError("register value does not fit its declared width")
    return a | (z << Z_BASE) | (ancillas << ADD_ANCILLA_BASE) | (b << B_BASE)


def unpack_state(state: int) -> tuple[int, int, int, int]:
    a = state & 0b11111
    z = (state >> Z_BASE) & 0b11111
    ancillas = (state >> ADD_ANCILLA_BASE) & 0b1111
    b = (state >> B_BASE) & 0b11111
    return a, b, z, ancillas


def _controlled_gate(gate: Gate, control: int) -> tuple[Gate, ...]:
    """Lift X/CCX to a controlled operation using the clean scratch wire."""
    if gate[0] == "X":
        target = gate[1]
        return (("X", SCRATCH), ("CCX", control, SCRATCH, target), ("X", SCRATCH))
    _, control_a, control_b, target = gate
    return (
        ("CCX", control, control_a, SCRATCH),
        ("CCX", SCRATCH, control_b, target),
        ("CCX", control, control_a, SCRATCH),
    )


def build_f17_variable_multiply_accumulate() -> ReversibleCircuit:
    """Build |a,b,z,0000> -> |a,b,z+a*b mod 17,0000>."""
    adder = build_f17_modular_addition()
    gates: list[Gate] = []
    # b = sum_i b_i*2^i. Add (2^i)*a only when b_i is set.
    for bit in range(5):
        weight = (1 << bit) % 17
        control = B_BASE + bit
        for _ in range(weight):
            for gate in adder.gates:
                gates.extend(_controlled_gate(gate, control))
    return ReversibleCircuit(tuple(gates))


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    inputs = [
        (a, b, pack_state(a, b))
        for a in range(17)
        for b in range(17)
    ]
    outputs = circuit.apply_batch([state for _, _, state in inputs])
    for (a, b, initial), output in zip(inputs, outputs):
        got_a, got_b, got_z, got_ancillas = unpack_state(output)
        expected = (a * b) % 17
        if (got_a, got_b, got_z, got_ancillas) != (a, b, expected, 0):
            raise AssertionError(
                f"product mismatch for a={a}, b={b}: "
                f"got {(got_a, got_b, got_z, got_ancillas)}"
            )
    # Check the exact inverse on representative nonzero accumulator states.
    inverse = circuit.inverse()
    inverse_inputs = [
        pack_state(a, b, z=(a + 2 * b) % 17)
        for a, b in ((0, 0), (1, 16), (3, 5), (8, 9), (16, 16))
    ]
    inverse_outputs = inverse.apply_batch(
        circuit.apply_batch(inverse_inputs)
    )
    if inverse_outputs != inverse_inputs:
        raise AssertionError("inverse restoration failed on representative states")
    return {
        "classification": "gate-level reversible variable F17 multiply-accumulate; toy arithmetic only",
        "operation": "|a,b,z,0000> -> |a,b,z+a*b mod 17,0000>",
        "qubits": TOTAL_QUBITS,
        "clean_ancillas": TOTAL_CLEAN_ANCILLAS,
        "gate_set": ["X", "CCX"],
        "gate_counts": circuit.gate_counts(),
        "total_gates": len(circuit.gates),
        "exhaustive_product_pairs": len(inputs),
        "inverse_restoration_cases": len(inverse_inputs),
        "binary_weighted_addition": True,
        "precomputed_product_table": False,
        "scope_limit": "not modular inversion, not elliptic-curve point addition, not secp256k1, not a Bitcoin key search",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = validate_circuit(build_f17_variable_multiply_accumulate())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
