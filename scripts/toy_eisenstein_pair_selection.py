"""Exact toy-field gate model for the paper's two-register Eisenstein unit selection.

The circuit implements controlled swaps around B <- -(A+B) mod p using
reversible modular addition and modular negation. It also implements the
controlled y-coordinate negation. Temporary carries are X-measured and
corrected by conditional CZ gates through the shared phase-aware LaneCircuit.

This is a reference reversible construction, not the paper's optimized
forward-only select_mcarry/deferred-phase-oracle resource model.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts.toy_eisenstein_structured_conversion import (
        K0, K1, LaneCircuit, _add, _controlled_swap, _majority,
        _materialize_operand, _unmajority,
    )
    from scripts.toy_eisenstein_pair_unit_conversion import (
        pair_unit_select_x, pair_unit_select_x_inverse,
    )
except ImportError:
    from toy_eisenstein_structured_conversion import (
        K0, K1, LaneCircuit, _add, _controlled_swap, _majority,
        _materialize_operand, _unmajority,
    )
    from toy_eisenstein_pair_unit_conversion import (
        pair_unit_select_x, pair_unit_select_x_inverse,
    )

CURVES = (
    {"label": "W=2", "width": 2, "field_prime": 13, "beta": 3, "group_order": 19},
    {"label": "W=3", "width": 3, "field_prime": 67, "beta": 37, "group_order": 73},
)


def _constant_bits(value: int, width: int) -> list:
    return [K1 if (value >> bit) & 1 else K0 for bit in range(width)]


def _controlled_constant_bits(control: int, value: int, width: int) -> list:
    return [control if (value >> bit) & 1 else K0 for bit in range(width)]


def _is_constant(value) -> bool:
    return value is K0 or value is K1


def _carry_do(circuit: LaneCircuit, operand, target: list[int], action,
              carry_in: int | None = None):
    width = len(target)
    padded = list(operand) + [K0] * (width - len(operand))
    carries = []
    carry = carry_in
    for bit in range(width):
        carry = _majority(circuit, padded[bit], target[bit], carry)
        carries.append(carry)
    result = action(carry)
    for bit in reversed(range(width)):
        x, cleanup = _materialize_operand(circuit, padded[bit])
        _unmajority(
            circuit, x, target[bit],
            carries[bit - 1] if bit else carry_in,
            carries[bit],
        )
        if cleanup:
            cleanup()
    return result


def _less_than_do(circuit: LaneCircuit, first, second: list[int], action):
    width = len(second)
    if isinstance(first, int):
        complement = ((1 << width) - 1) ^ first
        return _carry_do(circuit, _constant_bits(complement, width), second, action)
    if len(first) != width:
        raise ValueError("comparison registers must have equal width")
    for wire in first:
        circuit.x(wire)
    if any(_is_constant(bit) for bit in second):
        result = _carry_do(circuit, second, first, action)
    else:
        result = _carry_do(circuit, first, second, action)
    for wire in first:
        circuit.x(wire)
    return result


def _greater_equal_constant_do(circuit: LaneCircuit, register: list[int],
                               constant: int, action):
    width = len(register)
    complement = ((1 << width) - 1) ^ (constant - 1)
    return _carry_do(circuit, _constant_bits(complement, width), register, action)


def _all_zero_do(circuit: LaneCircuit, register: list[int], action) -> None:
    """Apply action to [register == 0], uncomputing the AND tree by X measurement."""
    for wire in register:
        circuit.x(wire)
    if len(register) == 1:
        action(register[0])
    else:
        chain = []
        current = register[0]
        for wire in register[1:]:
            temporary = circuit.and_(current, wire)
            chain.append((temporary, current, wire))
            current = temporary
        action(current)
        for temporary, first, second in reversed(chain):
            outcome = circuit.measure_x(temporary)
            circuit.cz(first, second, condition=outcome)
    for wire in register:
        circuit.x(wire)


def modular_add(circuit: LaneCircuit, addend: list[int], target: list[int],
                modulus: int, control: int | None = None) -> None:
    """target <- target + addend mod modulus, for canonical field inputs."""
    width = len(target)
    high = circuit.alloc(1)[0]
    extended = target + [high]
    if control is None:
        _add(circuit, addend, extended)
    else:
        _add(circuit, [("and", control, wire) for wire in addend], extended)
    _add(circuit, _constant_bits((1 << (width + 1)) - modulus, width + 1), extended)
    flag = circuit.alloc(1)[0]
    circuit.cx(high, flag)
    _add(circuit, _controlled_constant_bits(flag, modulus, width + 1), extended)
    circuit.free([high])

    if control is None:
        _less_than_do(
            circuit, target, addend,
            lambda carry: circuit.cx(carry, flag),
        )
        circuit.x(flag)
    else:
        _less_than_do(
            circuit, target, addend,
            lambda carry: circuit.ccx(control, carry, flag),
        )
        circuit.cx(control, flag)
        circuit.x(flag)
    circuit.free([flag])


def modular_negate(circuit: LaneCircuit, register: list[int],
                   modulus: int, control: int | None = None) -> None:
    """register <- -register mod modulus, optionally controlled; zero remains zero."""
    width = len(register)
    nonzero = circuit.alloc(1)[0]

    if control is None:
        _all_zero_do(circuit, register, lambda zero: circuit.cx(zero, nonzero))
        circuit.x(nonzero)
    else:
        def set_nonzero(zero: int) -> None:
            circuit.x(zero)
            circuit.ccx(control, zero, nonzero)
            circuit.x(zero)
        _all_zero_do(circuit, register, set_nonzero)

    for wire in register:
        circuit.cx(nonzero, wire)
    correction = (modulus + 1) % (1 << width)
    _add(
        circuit,
        _controlled_constant_bits(nonzero, correction, width),
        register,
    )

    if control is None:
        _all_zero_do(circuit, register, lambda zero: circuit.cx(zero, nonzero))
        circuit.x(nonzero)
    else:
        _all_zero_do(circuit, register, set_nonzero)
    circuit.free([nonzero])


def pair_selection_forward(circuit: LaneCircuit, dx: list[int], db: list[int],
                           j0: int, j1: int, modulus: int) -> None:
    """Dx <- beta**j*x using two controlled swaps and Db <- -(Dx+Db) mod p."""
    _controlled_swap(circuit, j0, dx, db)
    modular_add(circuit, dx, db, modulus)
    modular_negate(circuit, db, modulus)
    _controlled_swap(circuit, j1, dx, db)


def pair_selection_inverse(circuit: LaneCircuit, dx: list[int], db: list[int],
                           j0: int, j1: int, modulus: int) -> None:
    """Inverse sequence; the affine map B <- -A-B is an involution."""
    _controlled_swap(circuit, j1, dx, db)
    modular_add(circuit, dx, db, modulus)
    modular_negate(circuit, db, modulus)
    _controlled_swap(circuit, j0, dx, db)


def run_modular_add_case(modulus: int, *, force_outcome: int | None = None,
                         seed: int = 0) -> dict:
    width = modulus.bit_length()
    pairs = [(a, b) for a in range(modulus) for b in range(modulus)]
    circuit = LaneCircuit(len(pairs), seed=seed, force_outcome=force_outcome)
    addend = circuit.load([a for a, _ in pairs], width)
    target = circuit.load([b for _, b in pairs], width)
    initial_live = circuit.live
    modular_add(circuit, addend, target, modulus)
    output_a = circuit.read(addend)
    output_b = circuit.read(target)
    exact = all(
        (a_out, b_out) == (a, (a + b) % modulus)
        for (a, b), a_out, b_out in zip(pairs, output_a, output_b)
    )
    return {
        "modulus": modulus,
        "input_pairs_checked": len(pairs),
        "measurement_outcomes_recorded": circuit.measurements,
        "measurement_mode": (
            "forced_zero" if force_outcome == 0
            else "forced_one" if force_outcome == 1
            else "seeded_common_outcomes"
        ),
        "seed": seed,
        "exact": exact,
        "relative_phase_absent": circuit.phase_mask in (0, circuit.all_lanes),
        "clean_ancillas": circuit.freed_nonzero == 0 and circuit.live == initial_live,
        "toffoli": circuit.toffoli,
        "cnot": circuit.cnot,
        "standalone_peak_live_qubits": circuit.peak_live,
        "temporary_workspace_peak": circuit.peak_live - initial_live,
    }


def run_pair_selection_case(modulus: int, beta: int, *,
                            force_outcome: int | None = None,
                            seed: int = 0) -> dict:
    width = modulus.bit_length()
    inputs = [(x, unit) for x in range(modulus) for unit in range(3)]
    circuit = LaneCircuit(len(inputs), seed=seed, force_outcome=force_outcome)
    dx = circuit.load([x for x, _ in inputs], width)
    db = circuit.load([(beta * x) % modulus for x, _ in inputs], width)
    j0 = circuit.load([int(unit == 1) for _, unit in inputs], 1)[0]
    j1 = circuit.load([int(unit == 2) for _, unit in inputs], 1)[0]
    initial_live = circuit.live

    pair_selection_forward(circuit, dx, db, j0, j1, modulus)
    selected = circuit.read(dx)
    residual = circuit.read(db)
    forward_exact = all(
        (selected_value, residual_value)
        == pair_unit_select_x(x, beta * x, unit, modulus)
        for (x, unit), selected_value, residual_value in zip(inputs, selected, residual)
    )
    forward_phase_global = circuit.phase_mask in (0, circuit.all_lanes)
    forward_counts = {
        "toffoli": circuit.toffoli,
        "cnot": circuit.cnot,
        "x": circuit.x_count,
        "x_measurements": circuit.measurements,
        "standalone_peak_live_qubits": circuit.peak_live,
    }

    pair_selection_inverse(circuit, dx, db, j0, j1, modulus)
    restored_dx = circuit.read(dx)
    restored_db = circuit.read(db)
    restored_j0 = circuit.read([j0])
    restored_j1 = circuit.read([j1])
    inverse_exact = all(
        (a, b) == (x, (beta * x) % modulus)
        for (x, _), a, b in zip(inputs, restored_dx, restored_db)
    )
    controls_exact = (
        restored_j0 == [int(unit == 1) for _, unit in inputs]
        and restored_j1 == [int(unit == 2) for _, unit in inputs]
    )
    return {
        "modulus": modulus,
        "beta": beta,
        "input_x_unit_cases_checked": len(inputs),
        "measurement_outcomes_recorded": circuit.measurements,
        "measurement_mode": (
            "forced_zero" if force_outcome == 0
            else "forced_one" if force_outcome == 1
            else "seeded_common_outcomes"
        ),
        "seed": seed,
        "forward_matches_classical_pair_rule": forward_exact,
        "forward_relative_phase_absent": forward_phase_global,
        "inverse_restores_both_registers": inverse_exact,
        "unit_controls_unchanged": controls_exact,
        "inverse_relative_phase_absent": circuit.phase_mask in (0, circuit.all_lanes),
        "all_internal_ancillas_clean": (
            circuit.freed_nonzero == 0 and circuit.live == initial_live
        ),
        "forward_counts": forward_counts,
        "both_directions": {
            "toffoli": circuit.toffoli,
            "cnot": circuit.cnot,
            "x": circuit.x_count,
            "x_measurements": circuit.measurements,
            "standalone_peak_live_qubits": circuit.peak_live,
            "temporary_workspace_peak": circuit.peak_live - initial_live,
        },
    }


def run_controlled_y_negation_case(modulus: int, *,
                                   force_outcome: int | None = None,
                                   seed: int = 0) -> dict:
    width = modulus.bit_length()
    inputs = [(y, sign) for y in range(modulus) for sign in (0, 1)]
    circuit = LaneCircuit(len(inputs), seed=seed, force_outcome=force_outcome)
    y_register = circuit.load([y for y, _ in inputs], width)
    sign = circuit.load([bit for _, bit in inputs], 1)[0]
    initial_live = circuit.live
    modular_negate(circuit, y_register, modulus, sign)
    output_y = circuit.read(y_register)
    exact = all(
        output == (y if not bit else (-y) % modulus)
        for (y, bit), output in zip(inputs, output_y)
    )
    return {
        "modulus": modulus,
        "input_y_sign_cases_checked": len(inputs),
        "measurement_outcomes_recorded": circuit.measurements,
        "measurement_mode": (
            "forced_zero" if force_outcome == 0
            else "forced_one" if force_outcome == 1
            else "seeded_common_outcomes"
        ),
        "seed": seed,
        "exact": exact,
        "relative_phase_absent": circuit.phase_mask in (0, circuit.all_lanes),
        "clean_ancillas": circuit.freed_nonzero == 0 and circuit.live == initial_live,
        "toffoli": circuit.toffoli,
        "cnot": circuit.cnot,
        "standalone_peak_live_qubits": circuit.peak_live,
        "temporary_workspace_peak": circuit.peak_live - initial_live,
    }


def _branch_cases(run, modulus: int, beta: int | None = None) -> list[dict]:
    def invoke(force, seed):
        if beta is None:
            return run(modulus, force_outcome=force, seed=seed)
        return run(modulus, beta, force_outcome=force, seed=seed)
    return [invoke(0, 0), invoke(1, 0)] + [
        invoke(None, seed) for seed in range(8)
    ]


def build_report() -> dict:
    curves = {}
    for curve in CURVES:
        p = curve["field_prime"]
        beta = curve["beta"]
        if pow(beta, 3, p) != 1 or beta == 1:
            raise AssertionError("beta must be a nontrivial cube root of unity")

        add_cases = _branch_cases(run_modular_add_case, p)
        pair_cases = _branch_cases(run_pair_selection_case, p, beta)
        y_cases = _branch_cases(run_controlled_y_negation_case, p)
        if not all(
            case["exact"] and case["relative_phase_absent"] and case["clean_ancillas"]
            for case in add_cases + y_cases
        ):
            raise AssertionError(f"modular arithmetic failed for p={p}")
        if not all(
            case["forward_matches_classical_pair_rule"]
            and case["forward_relative_phase_absent"]
            and case["inverse_restores_both_registers"]
            and case["unit_controls_unchanged"]
            and case["inverse_relative_phase_absent"]
            and case["all_internal_ancillas_clean"]
            for case in pair_cases
        ):
            raise AssertionError(f"pair selection failed for p={p}")

        add_counts = add_cases[0]
        pair_counts = pair_cases[0]
        y_counts = y_cases[0]
        for cases, keys in (
            (add_cases, ("toffoli", "cnot", "standalone_peak_live_qubits")),
            (pair_cases, ("forward_counts", "both_directions")),
            (y_cases, ("toffoli", "cnot", "standalone_peak_live_qubits")),
        ):
            first = cases[0]
            if any(any(case[key] != first[key] for key in keys) for case in cases[1:]):
                raise AssertionError("resource counts changed across measurement branches")

        curves[curve["label"]] = {
            **curve,
            "modular_add": {
                "all_field_input_pairs_checked": p * p,
                "measurement_branches_checked": len(add_cases),
                "all_outputs_exact": True,
                "all_relative_phases_global": True,
                "all_ancillas_clean": True,
                "forward_toffoli": add_counts["toffoli"],
                "standalone_peak_live_qubits": add_counts["standalone_peak_live_qubits"],
                "temporary_workspace_peak": add_counts["temporary_workspace_peak"],
            },
            "pair_unit_selection": {
                "all_x_and_unit_cases_checked": 3 * p,
                "measurement_branches_checked": len(pair_cases),
                "forward_exact_against_existing_classical_rule": True,
                "inverse_restores_inputs_and_controls": True,
                "all_relative_phases_global": True,
                "all_ancillas_clean": True,
                "forward_counts": pair_counts["forward_counts"],
                "both_directions": pair_counts["both_directions"],
            },
            "controlled_y_negation": {
                "all_y_and_sign_cases_checked": 2 * p,
                "measurement_branches_checked": len(y_cases),
                "all_outputs_exact": True,
                "all_relative_phases_global": True,
                "all_ancillas_clean": True,
                "forward_toffoli": y_counts["toffoli"],
                "standalone_peak_live_qubits": y_counts["standalone_peak_live_qubits"],
                "temporary_workspace_peak": y_counts["temporary_workspace_peak"],
            },
        }

    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "exact small-field reversible modular arithmetic, pair-based six-unit selection "
            "and controlled y-negation; phase-aware toy checks; no physical QPU execution"
        ),
        "paper_reference": {
            "title": "How Small Can a Single Shor Run Be? Limits and Constructions for secp256k1",
            "arxiv": "https://arxiv.org/abs/2611.31585",
            "current_version_date": "2026-11-26",
            "appendix": "Appendix D, Unit-orbit digits",
            "public_implementation": (
                "https://github.com/a85tract/secp256k1-shor-runs/blob/main/src/o1/hexwin_add.py"
            ),
        },
        "method": {
            "x_selection": (
                "controlled swap j0; reversible modular addition B <- B+A mod p; "
                "modular negation B <- -B mod p; controlled swap j1"
            ),
            "y_selection": "controlled modular negation y <- (-1)^s y mod p",
            "carry_cleanup": "X-basis measurement with outcome-conditioned CZ feed-forward",
            "simulator": (
                "bit-sliced equal-amplitude basis lanes with one common measurement outcome "
                "per operation and phase masks for relative-phase checks"
            ),
            "not_the_optimized_paper_gadget": (
                "This is a reversible modular-add/modular-negate reference implementation. "
                "The paper's select_mcarry uses forward-only measured carries and a deferred "
                "phase oracle; its optimized resource count is not reproduced here."
            ),
        },
        "toy_curves": curves,
        "limitations": [
            "Only the small toy fields F_13 and F_67 are tested; no 256-bit secp256k1 field circuit is compiled.",
            "No table QROM, point-addition accumulator, deferred digit phase oracle, semiclassical QFT, or full Shor ECDLP circuit is included.",
            "Standalone workspace counts are not integrated point-addition-core peak-qubit estimates.",
            "No physical QPU, noise model, private-key search, Puzzle #71 candidate search, or transaction operation is performed.",
        ],
        "next_milestone": (
            "Port the paper's forward-only select_mcarry carry schedule and deferred digit phase oracle, "
            "then integrate it with the in-place descriptor conversion and QROM payload reads."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/toy_eisenstein_pair_selection.json"),
    )
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "curves": {
            label: {
                "pair_forward_toffoli": data["pair_unit_selection"]["forward_counts"]["toffoli"],
                "pair_both_directions_toffoli": data["pair_unit_selection"]["both_directions"]["toffoli"],
                "controlled_y_negation_toffoli": data["controlled_y_negation"]["forward_toffoli"],
            }
            for label, data in report["toy_curves"].items()
        },
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
