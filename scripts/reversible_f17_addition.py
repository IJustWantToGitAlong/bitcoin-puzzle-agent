"""Gate-level reversible F17 in-place modular addition.

Implements |x,z,0^3> -> |x,(z+x) mod 17,0^3> for valid x,z in 0..16.
The network is synthesized from controlled modular increments. Each increment
is decomposed into basis-state transpositions along Gray paths, and each
five-control NOT is decomposed into X and CCX gates with three clean ancillas.

This is a deliberately tiny-field circuit construction, not secp256k1 code.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

X_WIDTH = 5
Z_WIDTH = 5
ANCILLA_COUNT = 3
X_BASE = 0
Z_BASE = X_WIDTH
ANCILLA_BASE = X_WIDTH + Z_WIDTH
TOTAL_QUBITS = X_WIDTH + Z_WIDTH + ANCILLA_COUNT
Gate = tuple[str, int] | tuple[str, int, int, int]


@dataclass(frozen=True)
class ReversibleCircuit:
    gates: tuple[Gate, ...]
    qubit_count: int = TOTAL_QUBITS

    def inverse(self) -> "ReversibleCircuit":
        # X and CCX are self-inverse; reversing gate order gives U^-1.
        return ReversibleCircuit(tuple(reversed(self.gates)), self.qubit_count)

    def apply_basis(self, state: int) -> int:
        if not isinstance(state, int) or state < 0 or state >= (1 << self.qubit_count):
            raise ValueError("basis state is outside the circuit register")
        value = state
        for gate in self.gates:
            if gate[0] == "X":
                value ^= 1 << gate[1]
            else:
                _, control_a, control_b, target = gate
                if ((value >> control_a) & 1) and ((value >> control_b) & 1):
                    value ^= 1 << target
        return value

    def gate_counts(self) -> dict[str, int]:
        counts = Counter(gate[0] for gate in self.gates)
        return {name: counts.get(name, 0) for name in ("X", "CCX")}


class _Builder:
    def __init__(self) -> None:
        self.gates: list[Gate] = []

    def x(self, qubit: int) -> None:
        self.gates.append(("X", qubit))

    def ccx(self, control_a: int, control_b: int, target: int) -> None:
        self.gates.append(("CCX", control_a, control_b, target))

    def controlled_not_five_controls(
        self, controls: tuple[int, ...], target: int, control_values: tuple[int, ...]
    ) -> None:
        """Append a 5-control X using three clean ancillas and CCX gates."""
        if len(controls) != 5 or len(control_values) != 5:
            raise ValueError("this decomposition requires exactly five controls")
        anc = tuple(range(ANCILLA_BASE, ANCILLA_BASE + ANCILLA_COUNT))
        for wire, required in zip(controls, control_values):
            if required == 0:
                self.x(wire)
        self.ccx(controls[0], controls[1], anc[0])
        self.ccx(anc[0], controls[2], anc[1])
        self.ccx(anc[1], controls[3], anc[2])
        self.ccx(anc[2], controls[4], target)
        self.ccx(anc[1], controls[3], anc[2])
        self.ccx(anc[0], controls[2], anc[1])
        self.ccx(controls[0], controls[1], anc[0])
        for wire, required in reversed(tuple(zip(controls, control_values))):
            if required == 0:
                self.x(wire)

    def adjacent_swap(
        self, left: int, right: int, enabled_by_x_wire: int
    ) -> None:
        """Swap two adjacent 5-bit z-register basis states conditionally."""
        difference = left ^ right
        if difference == 0 or difference & (difference - 1):
            raise ValueError("adjacent swap endpoints must differ in one bit")
        target_bit = difference.bit_length() - 1
        controls_z = tuple(Z_BASE + bit for bit in range(Z_WIDTH) if bit != target_bit)
        controls = (enabled_by_x_wire,) + controls_z
        values = (1,) + tuple((left >> bit) & 1 for bit in range(Z_WIDTH) if bit != target_bit)
        self.controlled_not_five_controls(controls, Z_BASE + target_bit, values)

    @staticmethod
    def gray_path(left: int, right: int) -> list[int]:
        path = [left]
        current = left
        difference = left ^ right
        for bit in range(Z_WIDTH):
            if (difference >> bit) & 1:
                current ^= 1 << bit
                path.append(current)
        return path

    def transposition(self, left: int, right: int, enabled_by_x_wire: int) -> None:
        """Append a conditional transposition using a Gray path and its reverse."""
        path = self.gray_path(left, right)
        edges = list(zip(path, path[1:]))
        for a, b in edges:
            self.adjacent_swap(a, b, enabled_by_x_wire)
        for a, b in reversed(edges[:-1]):
            self.adjacent_swap(a, b, enabled_by_x_wire)

    def controlled_f17_increment(self, amount: int, enabled_by_x_wire: int) -> None:
        """Conditionally map each valid z to z+amount mod 17; leave 17..31 fixed."""
        amount %= 17
        if amount == 0:
            return
        cycle = [(index * amount) % 17 for index in range(17)]
        # The ordered transpositions implement the 17-cycle 0->amount->... .
        for member in cycle[1:]:
            self.transposition(cycle[0], member, enabled_by_x_wire)

    def build(self) -> ReversibleCircuit:
        # Binary decomposition x = sum_i x_i 2^i; add each enabled constant.
        for bit in range(X_WIDTH):
            self.controlled_f17_increment(1 << bit, X_BASE + bit)
        return ReversibleCircuit(tuple(self.gates))


def build_f17_modular_addition() -> ReversibleCircuit:
    """Build |x,z,0^3> -> |x,z+x mod 17,0^3> on valid five-bit operands."""
    return _Builder().build()


def build_f17_constant_translation(amount: int) -> ReversibleCircuit:
    """Build |z,0^8> -> |z+amount mod 17,0^8> using a clean constant addend register."""
    if not isinstance(amount, int):
        raise TypeError("amount must be an integer")
    amount %= 17
    base = build_f17_modular_addition()
    prefix = tuple(("X", X_BASE + bit) for bit in range(X_WIDTH) if (amount >> bit) & 1)
    # The constant is prepared, used as the addend, then unprepared.
    return ReversibleCircuit(prefix + base.gates + tuple(reversed(prefix)))


def build_f17_constant_multiply_accumulate(multiplier: int) -> ReversibleCircuit:
    """Build |a,z,0^3> -> |a,z+multiplier*a mod 17,0^3> by repeated reversible addition.

    This is a multiply-accumulate primitive with a classical fixed multiplier,
    not a variable-by-variable multiplier. Repeated addition keeps the input
    a register intact and uses no precomputed multiplication-result table.
    """
    if not isinstance(multiplier, int):
        raise TypeError("multiplier must be an integer")
    multiplier %= 17
    adder = build_f17_modular_addition()
    return ReversibleCircuit(adder.gates * multiplier)


def build_f17_modular_subtraction() -> ReversibleCircuit:
    """Build |x,z,0^3> -> |x,z-x mod 17,0^3> as the exact inverse of addition."""
    return build_f17_modular_addition().inverse()


def pack_state(x: int, z: int, ancillas: int = 0) -> int:
    if not 0 <= x < 32 or not 0 <= z < 32 or not 0 <= ancillas < 8:
        raise ValueError("register value does not fit its declared width")
    return x | (z << Z_BASE) | (ancillas << ANCILLA_BASE)


def unpack_state(state: int) -> tuple[int, int, int]:
    x = state & 0b11111
    z = (state >> Z_BASE) & 0b11111
    ancillas = (state >> ANCILLA_BASE) & 0b111
    return x, z, ancillas


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    cases = 0
    for x in range(17):
        for z in range(17):
            initial = pack_state(x, z)
            output = circuit.apply_basis(initial)
            got_x, got_z, got_ancillas = unpack_state(output)
            if (got_x, got_z, got_ancillas) != (x, (z + x) % 17, 0):
                raise AssertionError(
                    f"addition mismatch for x={x}, z={z}: "
                    f"got {(got_x, got_z, got_ancillas)}"
                )
            restored = circuit.inverse().apply_basis(output)
            if restored != initial:
                raise AssertionError(f"inverse failed for x={x}, z={z}")
            cases += 1
    constant_translation_cases = 0
    for amount in range(17):
        translation = build_f17_constant_translation(amount)
        for z in range(17):
            initial = pack_state(0, z)
            output = translation.apply_basis(initial)
            got_x, got_z, got_ancillas = unpack_state(output)
            if (got_x, got_z, got_ancillas) != (0, (z + amount) % 17, 0):
                raise AssertionError(
                    f"constant translation mismatch for amount={amount}, z={z}: "
                    f"got {(got_x, got_z, got_ancillas)}"
                )
            if translation.inverse().apply_basis(output) != initial:
                raise AssertionError(f"constant translation inverse failed for amount={amount}, z={z}")
            constant_translation_cases += 1
    subtract = build_f17_modular_subtraction()
    subtraction_cases = 0
    for x in range(17):
        for z in range(17):
            initial = pack_state(x, z)
            output = subtract.apply_basis(initial)
            got_x, got_z, got_ancillas = unpack_state(output)
            if (got_x, got_z, got_ancillas) != (x, (z - x) % 17, 0):
                raise AssertionError(
                    f"subtraction mismatch for x={x}, z={z}: "
                    f"got {(got_x, got_z, got_ancillas)}"
                )
            if subtract.inverse().apply_basis(output) != initial:
                raise AssertionError(f"subtraction inverse failed for x={x}, z={z}")
            subtraction_cases += 1
    return {
        "classification": "gate-level reversible F17 modular addition and subtraction; toy arithmetic only",
        "addition": "|x,z,000> -> |x,(z+x) mod 17,000>",
        "subtraction": "|x,z,000> -> |x,(z-x) mod 17,000>",
        "multiply_accumulate_c3": "|a,z,000> -> |a,(z+3a) mod 17,000>",
        "valid_operand_values": 17,
        "exhaustive_addition_input_pairs": cases,
        "exhaustive_subtraction_input_pairs": subtraction_cases,
        "exhaustive_constant_translation_cases": constant_translation_cases,
        "qubits": circuit.qubit_count,
        "clean_ancillas": ANCILLA_COUNT,
        "addition_gate_counts": circuit.gate_counts(),
        "subtraction_gate_counts": subtract.gate_counts(),
        "addition_total_gates": len(circuit.gates),
        "subtraction_total_gates": len(subtract.gates),
        "constant_translation_gate_counts": build_f17_constant_translation(1).gate_counts(),
        "multiply_accumulate_c3_gate_counts": build_f17_constant_multiply_accumulate(3).gate_counts(),
        "multiply_accumulate_c3_total_gates": len(build_f17_constant_multiply_accumulate(3).gates),
        "gate_set": ["X", "CCX"],
        "construction": "controlled constant increments; Gray-path transpositions; subtraction is exact inverse; no arithmetic result table",
        "inverse_restoration_checked": True,
        "scope_limit": "not elliptic-curve point addition, not secp256k1, not a Bitcoin key search",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = validate_circuit(build_f17_modular_addition())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
