"""Composed reversible F17 affine point addition with selector-controlled output fanout.

The expensive candidate arithmetic is computed and uncomputed unconditionally.
Only the ten candidate-to-output copies for distinct-x and ordinary doubling
are controlled by their one-hot selector. The equal-x inverse predicate is
computed into a clean temporary bit and its output toggle is selector-guarded.
Each large branch is built and applied sequentially to limit peak memory.

Toy F17 experiment only; not secp256k1 and not a Bitcoin key-search method.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

try:
    from scripts.reversible_f17_distinct_x_addition import (
        TOTAL_QUBITS as BRANCH_QUBITS, X3_TMP, Y3_TMP,
        build_distinct_x_affine_addition,
    )
    from scripts.reversible_f17_finite_y_doubling import build_finite_y_doubling
    from scripts.reversible_f17_equal_x_inverse_branch import build_equal_x_inverse_branch
    from scripts.reversible_f17_identity_addition import build_identity_addition_branch
    from scripts.reversible_f17_branch_selectors import (
        TOTAL_QUBITS as SELECTOR_QUBITS,
        SEL_DISTINCT_X, SEL_DOUBLING, SEL_EQUAL_X_INVERSE,
        build_branch_selector_circuit,
    )
    from scripts.toy_elliptic_curve import ToyCurve
except ModuleNotFoundError:
    from reversible_f17_distinct_x_addition import (
        TOTAL_QUBITS as BRANCH_QUBITS, X3_TMP, Y3_TMP,
        build_distinct_x_affine_addition,
    )
    from reversible_f17_finite_y_doubling import build_finite_y_doubling
    from reversible_f17_equal_x_inverse_branch import build_equal_x_inverse_branch
    from reversible_f17_identity_addition import build_identity_addition_branch
    from reversible_f17_branch_selectors import (
        TOTAL_QUBITS as SELECTOR_QUBITS,
        SEL_DISTINCT_X, SEL_DOUBLING, SEL_EQUAL_X_INVERSE,
        build_branch_selector_circuit,
    )
    from toy_elliptic_curve import ToyCurve

FIELD = 17
P_INFINITY, Q_INFINITY = 20, 21
OUT_X, OUT_Y, OUT_INFINITY = 22, 27, 32
SELECTOR_BASE = 33
SELECTOR_WORK_BASE = 37
IDENTITY_WORK_BASE = 67
BRANCH_WORK_BASE = 69
Gate = tuple[str, int] | tuple[str, int, int] | tuple[str, int, int, int]


def _map_gate(gate: Gate, mapping: Sequence[int]) -> Gate:
    if gate[0] == "X":
        return ("X", mapping[gate[1]])
    if gate[0] == "CX":
        return ("CX", mapping[gate[1]], mapping[gate[2]])
    return ("CCX", mapping[gate[1]], mapping[gate[2]], mapping[gate[3]])


def _apply_gates(wires: list[int], gates: Sequence[Gate],
                 mapping: Sequence[int], lane_mask: int,
                 reverse: bool = False, start: int = 0,
                 stop: int | None = None) -> None:
    end = len(gates) if stop is None else stop
    indices: Iterable[int] = range(end - 1, start - 1, -1) if reverse else range(start, end)
    for index in indices:
        gate = gates[index]
        if gate[0] == "X":
            wires[mapping[gate[1]]] ^= lane_mask
        elif gate[0] == "CX":
            control, target = mapping[gate[1]], mapping[gate[2]]
            wires[target] ^= wires[control]
        elif gate[0] == "CCX":
            control_a = mapping[gate[1]]
            control_b = mapping[gate[2]]
            target = mapping[gate[3]]
            wires[target] ^= wires[control_a] & wires[control_b]
        else:
            raise ValueError(f"unsupported gate type in composed F17 oracle: {gate[0]}")


def _selector_mapping() -> list[int]:
    mapping = list(range(SELECTOR_QUBITS))
    for bit in range(4):
        mapping[22 + bit] = SELECTOR_BASE + bit
    for wire in range(26, SELECTOR_QUBITS):
        mapping[wire] = SELECTOR_WORK_BASE + wire - 26
    return mapping


def _identity_mapping() -> list[int]:
    mapping = list(range(35))
    mapping[33] = IDENTITY_WORK_BASE
    mapping[34] = IDENTITY_WORK_BASE + 1
    return mapping


def _branch_mapping(qubit_count: int, infinity_target: int = OUT_INFINITY) -> list[int]:
    mapping = list(range(qubit_count))
    for bit in range(11):
        mapping[20 + bit] = OUT_X + bit
    mapping[30] = infinity_target
    for wire in range(31, qubit_count):
        mapping[wire] = BRANCH_WORK_BASE + wire - 31
    return mapping


@dataclass(frozen=True)
class ReversibleCircuit:
    qubit_count: int
    branch_workspace_qubits: int
    equal_predicate_temp: int

    def inverse(self) -> "ReversibleCircuit":
        # Every component is an XOR oracle wrapped as compute/copy/uncompute.
        # The selector sandwich therefore makes the complete operation an
        # involution on the declared input/output/workspace registers.
        return self

    def gate_counts(self) -> dict[str, int]:
        # Counts are obtained from the constituent builders without retaining
        # their very large gate arrays simultaneously.
        counts = Counter()
        for builder in (build_branch_selector_circuit,
                        build_identity_addition_branch,
                        build_distinct_x_affine_addition,
                        build_finite_y_doubling,
                        build_equal_x_inverse_branch):
            component = builder()
            unknown = {g[0] for g in component.gates} - {"X", "CX", "CCX"}
            if unknown:
                raise AssertionError(f"non-permutation gate types found: {sorted(unknown)}")
            counts.update(g[0] for g in component.gates)
            del component
        # Candidate output copies become CCX rather than CX; count the 20
        # additional CCX and remove the original 20 CX.
        counts["CX"] -= 20
        counts["CCX"] += 20
        return {name: counts.get(name, 0) for name in ("X", "CX", "CCX")}

    def apply_batch(self, states: list[int]) -> list[int]:
        if not states:
            return []
        limit = 1 << self.qubit_count
        if any(not isinstance(state, int) or state < 0 or state >= limit for state in states):
            raise ValueError("basis state outside composed circuit register")
        lane_mask = (1 << len(states)) - 1
        wires = [0] * self.qubit_count
        for lane, state in enumerate(states):
            lane_bit = 1 << lane
            for wire in range(self.qubit_count):
                if (state >> wire) & 1:
                    wires[wire] |= lane_bit

        # Compute selectors into a disjoint common-register workspace.
        selector = build_branch_selector_circuit()
        _apply_gates(wires, selector.gates, _selector_mapping(), lane_mask)
        del selector

        # Identity branch is self-guarded by the two infinity flags.
        identity = build_identity_addition_branch()
        _apply_gates(wires, identity.gates, _identity_mapping(), lane_mask)
        del identity

        # Distinct-x candidate: arithmetic is unconditionally reversible;
        # only its ten output fanout gates are selector-controlled.
        distinct = build_distinct_x_affine_addition()
        split = (len(distinct.gates) - 10) // 2
        if split < 1 or any(distinct.gates[split + 10 + i] != distinct.gates[split - 1 - i]
                            for i in range(split)):
            raise AssertionError("distinct-x circuit is not compute/copy/uncompute")
        branch_map = _branch_mapping(distinct.qubit_count)
        _apply_gates(wires, distinct.gates, branch_map, lane_mask, start=0, stop=split)
        for bit in range(5):
            wires[OUT_X + bit] ^= wires[SELECTOR_BASE + 1] & wires[branch_map[X3_TMP + bit]]
            wires[OUT_Y + bit] ^= wires[SELECTOR_BASE + 1] & wires[branch_map[Y3_TMP + bit]]
        _apply_gates(wires, distinct.gates, branch_map, lane_mask, start=split + 10)
        del distinct

        # Ordinary doubling uses the same clean scratch region sequentially.
        doubling = build_finite_y_doubling()
        split = (len(doubling.gates) - 10) // 2
        if split < 1 or any(doubling.gates[split + 10 + i] != doubling.gates[split - 1 - i]
                            for i in range(split)):
            raise AssertionError("doubling circuit is not compute/copy/uncompute")
        branch_map = _branch_mapping(doubling.qubit_count)
        _apply_gates(wires, doubling.gates, branch_map, lane_mask, start=0, stop=split)
        for bit in range(5):
            wires[OUT_X + bit] ^= wires[SELECTOR_BASE + 2] & wires[branch_map[X3_TMP + bit]]
            wires[OUT_Y + bit] ^= wires[SELECTOR_BASE + 2] & wires[branch_map[Y3_TMP + bit]]
        _apply_gates(wires, doubling.gates, branch_map, lane_mask, start=split + 10)
        del doubling

        # Compute raw equal-x predicate into a private flag, then gate the
        # infinity-output toggle with the finite-finite one-hot selector.
        equal = build_equal_x_inverse_branch()
        equal_map = _branch_mapping(equal.qubit_count, self.equal_predicate_temp)
        _apply_gates(wires, equal.gates, equal_map, lane_mask)
        wires[OUT_INFINITY] ^= wires[SELECTOR_BASE + 3] & wires[self.equal_predicate_temp]
        _apply_gates(wires, equal.gates, equal_map, lane_mask, reverse=True)
        del equal

        # Erase all selector bits and selector-oracle scratch.
        selector = build_branch_selector_circuit()
        _apply_gates(wires, selector.gates, _selector_mapping(), lane_mask, reverse=True)
        del selector

        outputs = [0] * len(states)
        for wire, lanes in enumerate(wires):
            while lanes:
                least = lanes & -lanes
                lane = least.bit_length() - 1
                outputs[lane] |= 1 << wire
                lanes ^= least
        return outputs


def build_composed_f17_addition() -> ReversibleCircuit:
    branch_workspace = BRANCH_QUBITS - 31
    equal_temp = BRANCH_WORK_BASE + branch_workspace
    qubits = equal_temp + 1
    return ReversibleCircuit(qubits, branch_workspace, equal_temp)


def pack_state(p: tuple[int, int] | None, q: tuple[int, int] | None,
               output_x: int = 0, output_y: int = 0,
               output_infinity: int = 0) -> int:
    for point in (p, q):
        if point is not None and (len(point) != 2 or any(
            not isinstance(v, int) or not 0 <= v < FIELD for v in point
        )):
            raise ValueError("finite coordinates must be canonical F17 elements")
    if not (0 <= output_x < 32 and 0 <= output_y < 32
            and output_infinity in (0, 1)):
        raise ValueError("output pattern outside declared register")
    px, py = (0, 0) if p is None else p
    qx, qy = (0, 0) if q is None else q
    return (px | (py << 5) | (qx << 10) | (qy << 15)
            | (int(p is None) << P_INFINITY) | (int(q is None) << Q_INFINITY)
            | (output_x << OUT_X) | (output_y << OUT_Y)
            | (output_infinity << OUT_INFINITY))


def unpack_state(state: int) -> tuple[
    tuple[int, int] | None, tuple[int, int] | None,
    tuple[int, int, int], int
]:
    p_inf, q_inf = (state >> P_INFINITY) & 1, (state >> Q_INFINITY) & 1
    p = None if p_inf else (state & 31, (state >> 5) & 31)
    q = None if q_inf else ((state >> 10) & 31, (state >> 15) & 31)
    output = ((state >> OUT_X) & 31, (state >> OUT_Y) & 31,
              (state >> OUT_INFINITY) & 1)
    used = ((1 << 22) - 1) | (31 << OUT_X) | (31 << OUT_Y) | (1 << OUT_INFINITY)
    workspace = state & ~used
    return p, q, output, workspace


def validate_circuit(circuit: ReversibleCircuit) -> dict[str, object]:
    curve = ToyCurve(17, 1, 4)
    finite = [(x, y) for x in range(FIELD) for y in range(FIELD)
              if curve.is_on_curve((x, y))]
    group = [None, *finite]
    patterns = ((0, 0, 0), (21, 10, 1), (31, 31, 0))
    cases = []
    branch_counts = Counter()
    for p in group:
        for q in group:
            result = curve.add(p, q)
            if p is None or q is None:
                branch = "identity"
            elif p[0] != q[0]:
                branch = "distinct_x"
            elif q == curve.negate(p):
                branch = "equal_x_inverse"
            else:
                branch = "doubling"
            branch_counts[branch] += 1
            rx, ry = (0, 0) if result is None else result
            expected = (rx, ry, int(result is None))
            for ox, oy, oi in patterns:
                cases.append((p, q, (ox ^ rx, oy ^ ry, oi ^ int(result is None)),
                              pack_state(p, q, ox, oy, oi), expected))
    initial = [case[3] for case in cases]
    outputs = circuit.apply_batch(initial)
    for case, state in zip(cases, outputs):
        p, q, output, workspace = unpack_state(state)
        if (p, q, output, workspace) != (case[0], case[1], case[2], 0):
            raise AssertionError(
                f"composed F17 addition mismatch P={case[0]} Q={case[1]}: "
                f"got {(p, q, output, workspace)}, expected {(case[0], case[1], case[2], 0)}"
            )
    restored = circuit.inverse().apply_batch(outputs)
    if restored != initial:
        raise AssertionError("full inverse failed to restore every composed input")
    return {
        "classification": "composed reversible F17 affine point-addition XOR oracle",
        "curve": "y^2 = x^3 + x + 4 mod 17",
        "group_order": len(group),
        "ordered_group_pairs_checked": len(group) ** 2,
        "output_patterns_per_pair": len(patterns),
        "basis_cases_checked": len(cases),
        "full_inverse_cases": len(restored),
        "branch_counts": {name: branch_counts[name] for name in (
            "identity", "distinct_x", "doubling", "equal_x_inverse")},
        "all_inputs_preserved": True,
        "all_workspace_zero": True,
        "all_output_patterns_correct": True,
        "full_inverse_restores_all_inputs": True,
        "lookup_table_used": False,
        "controlled_candidate_output_copies": 20,
        "arithmetic_control_strategy": "unconditional candidate compute/uncompute; selector controls only output fanout",
        "qubits": circuit.qubit_count,
        "gate_counts": circuit.gate_counts(),
        "gate_alphabet": ["X", "CX", "CCX"],
        "phase_gates": 0,
        "coherent_permutation_unitary": True,
        "total_gates": sum(circuit.gate_counts().values()),
        "scope_limit": "toy F17 only; not secp256k1 and no Bitcoin puzzle search",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = validate_circuit(build_composed_f17_addition())
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
