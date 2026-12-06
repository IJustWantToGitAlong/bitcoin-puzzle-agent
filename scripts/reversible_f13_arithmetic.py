"""Reversible F13 arithmetic foundation for the W=2 Eisenstein toy curve.

Implements modular addition and multiply-accumulate with X/CX/CCX gates.
The circuits are generated from controlled modular increments, not result
lookup tables. This is arithmetic infrastructure for the curve y^2=x^3+2
over F_13; it is not yet a complete affine point-adder.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

FIELD = 13
WIDTH = 4
ADD_A = 0
ADD_Z = 4
ADD_WORK = 8
ADD_QUBITS = 10
MUL_A = 0
MUL_Z = 4
MUL_WORK = 8
MUL_SCRATCH = 10
MUL_B = 11
MUL_QUBITS = 15
Gate = tuple[str, int] | tuple[str, int, int] | tuple[str, int, int, int]


@dataclass(frozen=True)
class ReversibleCircuit:
    gates: tuple[Gate, ...]
    qubit_count: int

    def inverse(self) -> "ReversibleCircuit":
        return ReversibleCircuit(tuple(reversed(self.gates)), self.qubit_count)

    def gate_counts(self) -> dict[str, int]:
        counts = Counter(g[0] for g in self.gates)
        return {name: counts.get(name, 0) for name in ("X", "CX", "CCX")}

    def apply_batch(self, states: list[int]) -> list[int]:
        if not states:
            return []
        limit = 1 << self.qubit_count
        if any(not isinstance(s, int) or s < 0 or s >= limit for s in states):
            raise ValueError("basis state outside circuit register")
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
        outputs = [0] * len(states)
        for wire, lanes in enumerate(wires):
            while lanes:
                bit = lanes & -lanes
                outputs[bit.bit_length() - 1] |= 1 << wire
                lanes ^= bit
        return outputs


def _controlled_x4(controls: tuple[int, ...], target: int,
                   required: tuple[int, ...], work: tuple[int, int]) -> list[Gate]:
    if len(controls) != 4 or len(required) != 4:
        raise ValueError("expected four controls")
    a0, a1 = work
    out: list[Gate] = [("X", q) for q, v in zip(controls, required) if v == 0]
    out.extend((
        ("CCX", controls[0], controls[1], a0),
        ("CCX", a0, controls[2], a1),
        ("CCX", a1, controls[3], target),
        ("CCX", a0, controls[2], a1),
        ("CCX", controls[0], controls[1], a0),
    ))
    out.extend(("X", q) for q, v in reversed(tuple(zip(controls, required))) if v == 0)
    return out


def _gray_path(left: int, right: int) -> list[int]:
    path = [left]
    current = left
    for bit in range(WIDTH):
        if ((left ^ right) >> bit) & 1:
            current ^= 1 << bit
            path.append(current)
    return path


def _conditional_swap(left: int, right: int, enable: int,
                      target_base: int, work: tuple[int, int]) -> list[Gate]:
    diff = left ^ right
    if diff == 0 or diff & (diff - 1):
        raise ValueError("swap endpoints must differ in one bit")
    target_bit = diff.bit_length() - 1
    controls = (enable,) + tuple(target_base + b for b in range(WIDTH) if b != target_bit)
    required = (1,) + tuple((left >> b) & 1 for b in range(WIDTH) if b != target_bit)
    return _controlled_x4(controls, target_base + target_bit, required, work)


def _conditional_transposition(left: int, right: int, enable: int,
                                target_base: int, work: tuple[int, int]) -> list[Gate]:
    path = _gray_path(left, right)
    edges = list(zip(path, path[1:]))
    out: list[Gate] = []
    for a, b in edges:
        out.extend(_conditional_swap(a, b, enable, target_base, work))
    for a, b in reversed(edges[:-1]):
        out.extend(_conditional_swap(a, b, enable, target_base, work))
    return out


def _controlled_increment(amount: int, enable: int, target_base: int,
                          work: tuple[int, int]) -> list[Gate]:
    amount %= FIELD
    if amount == 0:
        return []
    cycle = [(i * amount) % FIELD for i in range(FIELD)]
    out: list[Gate] = []
    for member in cycle[1:]:
        out.extend(_conditional_transposition(
            cycle[0], member, enable, target_base, work
        ))
    return out


def build_f13_modular_addition() -> ReversibleCircuit:
    """|a,z,00> -> |a,z+a mod 13,00> for canonical four-bit operands."""
    gates: list[Gate] = []
    for bit in range(WIDTH):
        gates.extend(_controlled_increment(
            1 << bit, ADD_A + bit, ADD_Z, (ADD_WORK, ADD_WORK + 1)
        ))
    return ReversibleCircuit(tuple(gates), ADD_QUBITS)


def _controlled_gate(gate: Gate, control: int, scratch: int) -> tuple[Gate, ...]:
    if gate[0] == "X":
        target = gate[1]
        return (("X", scratch), ("CCX", control, scratch, target), ("X", scratch))
    if gate[0] == "CX":
        _, inner, target = gate
        return (("CCX", control, inner, target),)
    _, ca, cb, target = gate
    return (("CCX", control, ca, scratch),
            ("CCX", scratch, cb, target),
            ("CCX", control, ca, scratch))


def build_f13_multiply_accumulate() -> ReversibleCircuit:
    """|a,b,z,000> -> |a,b,z+a*b mod 13,000> on canonical F13 operands."""
    adder = build_f13_modular_addition()
    gates: list[Gate] = []
    for bit in range(WIDTH):
        control = MUL_B + bit
        for _ in range(1 << bit):
            mapping = {
                ADD_A + i: MUL_A + i for i in range(WIDTH)
            } | {
                ADD_Z + i: MUL_Z + i for i in range(WIDTH)
            } | {
                ADD_WORK + i: MUL_WORK + i for i in range(2)
            }
            for gate in adder.gates:
                if gate[0] == "X":
                    mapped: Gate = ("X", mapping[gate[1]])
                elif gate[0] == "CX":
                    mapped = ("CX", mapping[gate[1]], mapping[gate[2]])
                else:
                    mapped = ("CCX", mapping[gate[1]], mapping[gate[2]], mapping[gate[3]])
                gates.extend(_controlled_gate(mapped, control, MUL_SCRATCH))
    return ReversibleCircuit(tuple(gates), MUL_QUBITS)



INV_X = 0
INV_Z = 4
INV_P2 = 8
INV_P4 = 12
INV_P8 = 16
INV_P11 = 20
INV_WORK = 24
INV_QUBITS = 27


def _remap_gate(gate: Gate, mapping: dict[int, int]) -> Gate:
    if gate[0] == "X":
        return ("X", mapping[gate[1]])
    if gate[0] == "CX":
        return ("CX", mapping[gate[1]], mapping[gate[2]])
    return ("CCX", mapping[gate[1]], mapping[gate[2]], mapping[gate[3]])


def _mapped_mac(a_base: int, b_base: int, z_base: int,
                reverse: bool = False) -> list[Gate]:
    mac = build_f13_multiply_accumulate()
    mapping = {
        **{MUL_A + i: a_base + i for i in range(WIDTH)},
        **{MUL_B + i: b_base + i for i in range(WIDTH)},
        **{MUL_Z + i: z_base + i for i in range(WIDTH)},
        **{MUL_WORK + i: INV_WORK + i for i in range(2)},
        MUL_SCRATCH: INV_WORK + 2,
    }
    source = reversed(mac.gates) if reverse else mac.gates
    return [_remap_gate(gate, mapping) for gate in source]


def _mapped_add(a_base: int, z_base: int) -> list[Gate]:
    adder = build_f13_modular_addition()
    mapping = {
        **{ADD_A + i: a_base + i for i in range(WIDTH)},
        **{ADD_Z + i: z_base + i for i in range(WIDTH)},
        ADD_WORK: INV_WORK,
        ADD_WORK + 1: INV_WORK + 1,
    }
    return [_remap_gate(gate, mapping) for gate in adder.gates]


def _copy_register(source: int, target: int) -> list[Gate]:
    return [("CX", source + bit, target + bit) for bit in range(WIDTH)]


def build_f13_inverse_translation() -> ReversibleCircuit:
    """|x,z,0^23> -> |x,z+inv(x) mod 13,0^23>, inv(0)=0."""
    gates: list[Gate] = []
    for source, target in ((INV_X, INV_P2), (INV_P2, INV_P4), (INV_P4, INV_P8)):
        gates.extend(_copy_register(source, MUL_A))
        gates.extend(_copy_register(source, MUL_B))
        gates.extend(_mapped_mac(MUL_A, MUL_B, target))
        gates.extend(_copy_register(source, MUL_B))
        gates.extend(_copy_register(source, MUL_A))

    # x^11 = x^8 * x^2 * x. Fermat inversion is defined as zero at x=0.
    gates.extend(_mapped_mac(INV_P8, INV_P2, INV_P11))
    gates.append(("X", MUL_B))
    gates.extend(_mapped_mac(INV_X, MUL_B, INV_P11))
    gates.append(("X", MUL_B))
    gates.extend(_mapped_add(INV_P11, INV_Z))

    gates.extend(_mapped_mac(INV_X, MUL_B, INV_P11, reverse=True))
    gates.append(("X", MUL_B))
    gates.extend(_mapped_mac(INV_P8, INV_P2, INV_P11, reverse=True))
    for source, target in ((INV_P4, INV_P8), (INV_P2, INV_P4), (INV_X, INV_P2)):
        gates.extend(_copy_register(source, MUL_A))
        gates.extend(_copy_register(source, MUL_B))
        gates.extend(_mapped_mac(MUL_A, MUL_B, target, reverse=True))
        gates.extend(_copy_register(source, MUL_B))
        gates.extend(_copy_register(source, MUL_A))
    return ReversibleCircuit(tuple(gates), INV_QUBITS)


def validate_arithmetic() -> dict[str, object]:
    add = build_f13_modular_addition()
    add_inputs = [a | (z << ADD_Z) for a in range(FIELD) for z in range(FIELD)]
    add_outputs = add.apply_batch(add_inputs)
    for a, z, state in ((a, z, add_inputs[a * FIELD + z])
                        for a in range(FIELD) for z in range(FIELD)):
        got_a = state & 15
        out = add_outputs[a * FIELD + z]
        got_z = (out >> ADD_Z) & 15
        work = (out >> ADD_WORK) & 3
        if (got_a, got_z, work) != (a, (z + a) % FIELD, 0):
            raise AssertionError(f"F13 addition mismatch a={a}, z={z}")
        if add.inverse().apply_batch([out])[0] != state:
            raise AssertionError(f"F13 addition inverse mismatch a={a}, z={z}")

    mul = build_f13_multiply_accumulate()
    mul_inputs = [
        a | (z << MUL_Z) | (b << MUL_B)
        for a in range(FIELD) for b in range(FIELD) for z in range(FIELD)
    ]
    mul_outputs = mul.apply_batch(mul_inputs)
    for a in range(FIELD):
        for b in range(FIELD):
            for z in range(FIELD):
                index = (a * FIELD + b) * FIELD + z
                out = mul_outputs[index]
                got_a = out & 15
                got_z = (out >> MUL_Z) & 15
                got_b = (out >> MUL_B) & 15
                work = (out >> MUL_WORK) & 7
                if (got_a, got_b, got_z, work) != (a, b, (z + a * b) % FIELD, 0):
                    raise AssertionError(f"F13 multiply-accumulate mismatch a={a}, b={b}, z={z}")
    inverse_inputs = [
        a | (z << MUL_Z) | (b << MUL_B)
        for a, b, z in ((0, 0, 0), (1, 12, 7), (5, 9, 3), (12, 12, 12))
    ]
    inverse = mul.inverse()
    for state in inverse_inputs:
        forward = mul.apply_batch([state])[0]
        if inverse.apply_batch([forward])[0] != state:
            raise AssertionError("F13 multiply-accumulate inverse restoration failed")
    inverse_circuit = build_f13_inverse_translation()
    inverse_inputs = [x | (z << INV_Z) for x in range(FIELD) for z in range(FIELD)]
    inverse_outputs = inverse_circuit.apply_batch(inverse_inputs)
    for x in range(FIELD):
        expected_inverse = 0 if x == 0 else pow(x, FIELD - 2, FIELD)
        for z in range(FIELD):
            index = x * FIELD + z
            out = inverse_outputs[index]
            if (out & 15, (out >> INV_Z) & 15, (out >> INV_WORK) & 7) != (
                x, (z + expected_inverse) % FIELD, 0
            ):
                raise AssertionError(f"F13 inverse translation mismatch x={x}, z={z}")
            if inverse_circuit.inverse().apply_batch([out])[0] != inverse_inputs[index]:
                raise AssertionError(f"F13 inverse translation restoration failed x={x}, z={z}")

    return {
        "classification": "reversible F13 modular arithmetic foundation",
        "field": "F_13",
        "gate_set": ["X", "CX", "CCX"],
        "addition": {
            "operation": "|a,z,00> -> |a,z+a mod 13,00>",
            "qubits": add.qubit_count,
            "basis_pairs_checked": FIELD * FIELD,
            "inverse_restoration_checked": True,
            "gate_counts": add.gate_counts(),
            "total_gates": len(add.gates),
        },
        "multiply_accumulate": {
            "operation": "|a,b,z,000> -> |a,b,z+a*b mod 13,000>",
            "qubits": mul.qubit_count,
            "basis_triples_checked": FIELD ** 3,
            "all_work_zero": True,
            "inverse_restoration_cases": len(inverse_inputs),
            "gate_counts": mul.gate_counts(),
            "total_gates": len(mul.gates),
        },
        "inverse_translation": {
            "operation": "|x,z,0^23> -> |x,z+inv(x) mod 13,0^23>",
            "qubits": inverse_circuit.qubit_count,
            "basis_pairs_checked": FIELD * FIELD,
            "inverse_restoration_checked": True,
            "gate_counts": inverse_circuit.gate_counts(),
            "total_gates": len(inverse_circuit.gates),
            "exponent": 11,
        },
        "lookup_table_used": False,
        "scope_limit": "arithmetic primitives only; not yet an affine point-addition circuit",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(validate_arithmetic(), indent=2, sort_keys=True))
