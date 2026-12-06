"""Exact controlled lifting for X/CX/CCX branch circuits.

A clean external selector controls a branch circuit gate by gate. Controlled
CCX is decomposed with one clean reusable ancilla:
CCX(a,b,t); CCX(selector,ancilla,target); CCX(a,b,t).
This is an exact reversible construction, not an optimized one.
"""
from __future__ import annotations

from collections.abc import Iterable

Gate = tuple[str, int] | tuple[str, int, int] | tuple[str, int, int, int]


def lift_controlled_gate(gate: Gate, selector: int, ancilla: int) -> tuple[Gate, ...]:
    if selector < 0 or ancilla < 0 or selector == ancilla:
        raise ValueError("selector and ancilla must be distinct nonnegative wires")
    wires = gate[1:]
    if selector in wires or ancilla in wires:
        raise ValueError("selector and reusable ancilla must be distinct from branch wires")
    if gate[0] == "X" and len(gate) == 2:
        return (("CX", selector, gate[1]),)
    if gate[0] == "CX" and len(gate) == 3:
        return (("CCX", selector, gate[1], gate[2]),)
    if gate[0] == "CCX" and len(gate) == 4:
        a, b, target = gate[1:]
        return (
            ("CCX", a, b, ancilla),
            ("CCX", selector, ancilla, target),
            ("CCX", a, b, ancilla),
        )
    raise ValueError(f"unsupported gate: {gate!r}")


def lift_controlled_circuit(gates: Iterable[Gate], selector: int,
                            ancilla: int) -> tuple[Gate, ...]:
    lifted: list[Gate] = []
    for gate in gates:
        lifted.extend(lift_controlled_gate(gate, selector, ancilla))
    return tuple(lifted)


def apply_basis(gates: Iterable[Gate], state: int) -> int:
    for gate in gates:
        if gate[0] == "X":
            state ^= 1 << gate[1]
        elif gate[0] == "CX":
            if (state >> gate[1]) & 1:
                state ^= 1 << gate[2]
        elif gate[0] == "CCX":
            if ((state >> gate[1]) & 1) and ((state >> gate[2]) & 1):
                state ^= 1 << gate[3]
        else:
            raise ValueError(f"unsupported gate: {gate!r}")
    return state
