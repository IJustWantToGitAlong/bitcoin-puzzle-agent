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


class _CarryDot:
    """Parity of measured X outcomes selected by a classical carry-vector bitset."""

    def __init__(self, outcomes: list[int]):
        self.outcomes = list(outcomes)

    def __call__(self, carry_vector: int) -> int:
        parity = 0
        for bit, outcome in enumerate(self.outcomes):
            if (carry_vector >> bit) & 1:
                parity ^= outcome
        return parity


def _spread_measurements(outcomes: list[int], positions: list[int]) -> list[int]:
    spread = [0] * (max(positions) + 1 if positions else 0)
    for outcome, position in zip(outcomes, positions):
        spread[position] = outcome
    return spread


def _carry_vector(first: int, second: int, width: int) -> int:
    """Bit i is the carry into bit i of first+second; bit zero is always clear."""
    return (((first + second) ^ first ^ second) & ((1 << (width + 1)) - 1)) & ~1


def _forward_add_measured(circuit: LaneCircuit, operand, target: list[int],
                          records: list, carry_function) -> None:
    """Forward-only ripple add; each carry is X-measured after its last use."""
    width = len(target)
    padded = list(operand) + [K0] * (width - len(operand))
    carry = None
    outcomes = []
    positions = []
    for bit in range(width):
        next_carry = (
            _majority(circuit, padded[bit], target[bit], carry)
            if bit < width - 1 else None
        )
        if carry is not None:
            circuit.cx(carry, target[bit])
        value, cleanup = _materialize_operand(circuit, padded[bit])
        if value is K1:
            circuit.x(target[bit])
        elif value is not K0:
            circuit.cx(value, target[bit])
        if cleanup:
            cleanup()
        if carry is not None:
            circuit.measure_x(carry)
            outcomes.append(circuit.measurement_record[-1])
            positions.append(bit)
        carry = next_carry
    records.append((
        _CarryDot(_spread_measurements(outcomes, positions)),
        carry_function,
    ))


def _forward_carry_out_measured(circuit: LaneCircuit, operand, target: list[int],
                                output: int, records: list, carry_function) -> None:
    """Compute only the carry-out, X-measuring every carry after its last use."""
    width = len(target)
    padded = list(operand) + [K0] * (width - len(operand))
    carry = None
    outcomes = []
    positions = []
    for bit in range(width):
        next_carry = _majority(circuit, padded[bit], target[bit], carry)
        if carry is not None:
            circuit.measure_x(carry)
            outcomes.append(circuit.measurement_record[-1])
            positions.append(bit)
        carry = next_carry
    if carry is not None:
        circuit.cx(carry, output)
        circuit.measure_x(carry)
        outcomes.append(circuit.measurement_record[-1])
        positions.append(width)
    records.append((
        _CarryDot(_spread_measurements(outcomes, positions)),
        carry_function,
    ))


def select_mcarry(circuit: LaneCircuit, dx: list[int], db: list[int],
                  j0: int, j1: int, modulus: int, width: int,
                  xs: list[int], beta_xs: list[int], records: list,
                  multiplier: int = 1) -> None:
    """Port of the paper's forward-only select_mcarry carry schedule.

    The data map is computed in place. Measurement-dependent phases are recorded
    in records and must be corrected by the synthesized split-unary phase oracle
    before using the selected point coherently.
    """
    extra, reduce_flag = circuit.alloc(2)
    _controlled_swap(circuit, j0, dx, db)

    def values(key: int, unit: int) -> tuple[int, int]:
        x_value = multiplier * xs[key] % modulus
        beta_value = multiplier * beta_xs[key] % modulus
        return (beta_value, x_value) if unit == 1 else (x_value, beta_value)

    total = list(db) + [extra]
    extended_width = width + 1
    _forward_add_measured(
        circuit, list(dx), total, records,
        lambda key, sign, unit: _carry_vector(
            *values(key, unit), extended_width
        ),
    )
    negative_modulus = (1 << extended_width) - modulus
    _forward_carry_out_measured(
        circuit, _constant_bits(negative_modulus, extended_width),
        total, reduce_flag, records,
        lambda key, sign, unit: _carry_vector(
            negative_modulus, sum(values(key, unit)), extended_width
        ),
    )
    for wire in total:
        circuit.x(wire)

    def value_sum(key: int, unit: int) -> int:
        return sum(values(key, unit))

    _forward_add_measured(
        circuit, _constant_bits(1, extended_width), total, records,
        lambda key, sign, unit: _carry_vector(
            1, ((1 << extended_width) - 1) ^ value_sum(key, unit),
            extended_width,
        ),
    )
    _forward_add_measured(
        circuit, _constant_bits(modulus, extended_width), total, records,
        lambda key, sign, unit: _carry_vector(
            modulus, (-value_sum(key, unit)) % (1 << extended_width),
            extended_width,
        ),
    )
    _forward_add_measured(
        circuit,
        [reduce_flag if (modulus >> bit) & 1 else K0
         for bit in range(extended_width)],
        total,
        records,
        lambda key, sign, unit: _carry_vector(
            modulus if value_sum(key, unit) >= modulus else 0,
            (modulus - value_sum(key, unit)) % (1 << extended_width),
            extended_width,
        ),
    )
    circuit.measure_x(reduce_flag)
    records.append((
        _CarryDot([circuit.measurement_record[-1]]),
        lambda key, sign, unit: (
            1 if value_sum(key, unit) >= modulus else 0
        ),
    ))
    circuit.free([extra])
    _controlled_swap(circuit, j1, dx, db)


def _deferred_phase_value(records: list, key: int, sign: int, unit: int) -> int:
    parity = 0
    for dot, carry_function in records:
        parity ^= dot(carry_function(key, sign, unit))
    return parity


def _deferred_phase_mask(records: list, inputs: list[tuple[int, int, int]]) -> int:
    """Independent bit-sliced truth-table reference for the phase oracle."""
    mask = 0
    for lane, (key, sign, unit) in enumerate(inputs):
        if _deferred_phase_value(records, key, sign, unit):
            mask |= 1 << lane
    return mask


def _unary_iterate(circuit: LaneCircuit, control: int | None, bits: list[int],
                   callback, index: int = 0) -> None:
    """Measurement-assisted unary iteration, following the paper's QROM pattern."""
    if not bits:
        callback(control, index)
        return
    bit, rest = bits[0], bits[1:]
    shift = len(rest)
    if control is None:
        _unary_iterate(circuit, bit, rest, callback, index | (1 << shift))
        circuit.x(bit)
        _unary_iterate(circuit, bit, rest, callback, index)
        circuit.x(bit)
    else:
        temporary = circuit.and_(control, bit)
        _unary_iterate(circuit, temporary, rest, callback, index | (1 << shift))
        circuit.cx(control, temporary)
        _unary_iterate(circuit, temporary, rest, callback, index)
        outcome = circuit.measure_x(temporary)
        circuit.x(bit)
        circuit.cz(control, bit, condition=outcome)
        circuit.x(bit)


def synthesize_split_unary_phase_oracle(
    circuit: LaneCircuit,
    address: list[int],
    sign: int,
    j0: int,
    j1: int,
    records: list,
    modulus: int,
    low_address_bits: int | None = None,
) -> dict:
    """Synthesize the toy deferred phase function as a split-unary QROM oracle.

    Low address bits are converted to a one-hot register. The remaining address
    bits and (sign,j0,j1) are traversed by unary iteration; each leaf applies
    controlled-Z gates to the one-hot entries selected by the recorded phase
    function. The one-hot register is then uncomputed by the same measured
    unary-iteration network.

    This is a generic one-coordinate toy decomposition, not the paper's
    specialized caterpillar tree over canonical two-coordinate Eisenstein
    residues.
    """
    width = len(address)
    if width < 2:
        raise ValueError("split-unary phase oracle requires at least two address bits")
    if low_address_bits is None:
        low_address_bits = width // 2
    if not 1 <= low_address_bits < width:
        raise ValueError("low_address_bits must split the address register")

    high_bits = list(reversed(address[low_address_bits:]))
    low_bits = list(reversed(address[:low_address_bits]))
    high_control_bits = len(high_bits) + 3
    onehot_count = 1 << low_address_bits
    base_live = circuit.live
    peak_before = circuit.peak_live
    toffoli_before = circuit.toffoli
    measurements_before = circuit.measurements
    onehot = circuit.alloc(onehot_count)

    _unary_iterate(
        circuit, None, low_bits,
        lambda path, index: circuit.cx(path, onehot[index]),
    )

    phase_terms = 0

    def phase_leaf(path: int, packed: int) -> None:
        nonlocal phase_terms
        j1_value = packed & 1
        j0_value = (packed >> 1) & 1
        sign_value = (packed >> 2) & 1
        high_value = packed >> 3
        unit = j0_value + 2 * j1_value
        for low_value in range(onehot_count):
            key = (high_value << low_address_bits) | low_value
            if key >= modulus or unit == 3:
                continue
            if _deferred_phase_value(records, key, sign_value, unit):
                circuit.cz(path, onehot[low_value])
                phase_terms += 1

    _unary_iterate(circuit, None, high_bits + [sign, j0, j1], phase_leaf)
    _unary_iterate(
        circuit, None, low_bits,
        lambda path, index: circuit.cx(path, onehot[index]),
    )
    onehot_clean = all(circuit.wires[wire] == 0 for wire in onehot)
    circuit.free(onehot)

    workspace_peak = onehot_count + max(
        low_address_bits - 1, high_control_bits - 1
    )
    oracle_peak = base_live + workspace_peak
    if circuit.peak_live != max(peak_before, oracle_peak):
        raise AssertionError("split-unary phase-oracle peak workspace mismatch")
    return {
        "low_address_bits": low_address_bits,
        "high_control_bits": high_control_bits,
        "onehot_qubits": onehot_count,
        "toffoli": circuit.toffoli - toffoli_before,
        "x_measurements": circuit.measurements - measurements_before,
        "conditional_cz_terms": phase_terms,
        "workspace_peak_qubits": workspace_peak,
        "peak_live_qubits": oracle_peak,
        "onehot_register_clean": onehot_clean,
    }


def run_optimized_select_mcarry_case(
    modulus: int, beta: int, multiplier: int = 1, *,
    force_outcome: int | None = None, seed: int = 0,
) -> dict:
    width = modulus.bit_length()
    inputs = [
        (key, sign, unit)
        for key in range(modulus)
        for sign in (0, 1)
        for unit in range(3)
    ]
    xs = list(range(modulus))
    beta_xs = [(beta * value) % modulus for value in xs]
    circuit = LaneCircuit(len(inputs), seed=seed, force_outcome=force_outcome)
    dx = circuit.load(
        [multiplier * xs[key] % modulus for key, sign, unit in inputs], width
    )
    db = circuit.load(
        [multiplier * beta_xs[key] % modulus for key, sign, unit in inputs], width
    )
    j0 = circuit.load([int(unit == 1) for key, sign, unit in inputs], 1)[0]
    j1 = circuit.load([int(unit == 2) for key, sign, unit in inputs], 1)[0]
    initial_live = circuit.live
    records = []
    select_mcarry(
        circuit, dx, db, j0, j1, modulus, width,
        xs, beta_xs, records, multiplier,
    )

    selected = circuit.read(dx)
    residual = circuit.read(db)
    exact = True
    for (key, sign_value, unit), selected_value, residual_value in zip(
        inputs, selected, residual
    ):
        x_value = multiplier * xs[key] % modulus
        beta_value = beta * x_value % modulus
        third_value = (-x_value - beta_value) % modulus
        expected = (
            (x_value, third_value) if unit == 0
            else (beta_value, third_value) if unit == 1
            else (third_value, x_value)
        )
        if (selected_value % modulus, residual_value % modulus) != expected:
            exact = False
            break

    selection_toffoli = circuit.toffoli
    selection_measurements = circuit.measurements
    selection_peak = circuit.peak_live
    address = circuit.load([key for key, sign, unit in inputs], width)
    sign_wire = circuit.load([sign for key, sign, unit in inputs], 1)[0]
    phase_before = circuit.phase_mask
    phase_before_global = phase_before in (0, circuit.all_lanes)
    expected_correction = _deferred_phase_mask(records, inputs)
    oracle = synthesize_split_unary_phase_oracle(
        circuit, address, sign_wire, j0, j1, records, modulus
    )
    actual_correction = circuit.phase_mask ^ phase_before
    oracle_matches_expected = (
        (actual_correction ^ expected_correction) in (0, circuit.all_lanes)
    )
    phase_after_global = circuit.phase_mask in (0, circuit.all_lanes)
    controls_unchanged = (
        circuit.read([j0]) == [int(unit == 1) for key, sign, unit in inputs]
        and circuit.read([j1]) == [int(unit == 2) for key, sign, unit in inputs]
    )
    address_sign_unchanged = (
        circuit.read(address) == [key for key, sign, unit in inputs]
        and circuit.read([sign_wire]) == [sign for key, sign, unit in inputs]
    )
    ancillas_clean = (
        oracle["onehot_register_clean"]
        and circuit.freed_nonzero == 0
        and circuit.live == initial_live + width + 1
    )
    return {
        "modulus": modulus,
        "beta": beta,
        "multiplier": multiplier,
        "input_x_sign_unit_cases_checked": len(inputs),
        "forward_matches_classical_pair_rule_mod_p": exact,
        "phase_before_correction_global": phase_before_global,
        "phase_bits_before_correction": phase_before.bit_count(),
        "phase_correction_applied_lanes": expected_correction.bit_count(),
        "phase_oracle_matches_expected_truth_table": oracle_matches_expected,
        "phase_after_correction_global": phase_after_global,
        "deferred_phase_records": len(records),
        "x_measurements": selection_measurements,
        "toffoli": selection_toffoli,
        "standalone_peak_live_qubits": selection_peak,
        "temporary_workspace_peak": selection_peak - initial_live,
        "phase_oracle_toffoli": oracle["toffoli"],
        "phase_oracle_x_measurements": oracle["x_measurements"],
        "phase_oracle_cz_terms": oracle["conditional_cz_terms"],
        "phase_oracle_low_address_bits": oracle["low_address_bits"],
        "phase_oracle_high_control_bits": oracle["high_control_bits"],
        "phase_oracle_onehot_qubits": oracle["onehot_qubits"],
        "phase_oracle_workspace_peak": oracle["workspace_peak_qubits"],
        "phase_oracle_peak_live_qubits": oracle["peak_live_qubits"],
        "combined_peak_live_qubits": circuit.peak_live,
        "total_toffoli": circuit.toffoli,
        "total_x_measurements": circuit.measurements,
        "unit_controls_unchanged": controls_unchanged,
        "address_and_sign_unchanged": address_sign_unchanged,
        "all_internal_ancillas_clean": ancillas_clean,
        "zero_may_be_encoded_as_modulus": True,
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
        optimized_cases = []
        for multiplier in (1, 3):
            optimized_cases.extend(
                [
                    run_optimized_select_mcarry_case(
                        p, beta, multiplier, force_outcome=0
                    ),
                    run_optimized_select_mcarry_case(
                        p, beta, multiplier, force_outcome=1
                    ),
                ]
            )
            optimized_cases.extend(
                run_optimized_select_mcarry_case(
                    p, beta, multiplier, seed=seed
                )
                for seed in range(8)
            )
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
            raise AssertionError(f"reference pair selection failed for p={p}")
        if not all(
            case["forward_matches_classical_pair_rule_mod_p"]
            and case["phase_oracle_matches_expected_truth_table"]
            and case["phase_after_correction_global"]
            and case["unit_controls_unchanged"]
            and case["address_and_sign_unchanged"]
            and case["all_internal_ancillas_clean"]
            for case in optimized_cases
        ):
            raise AssertionError(f"optimized select_mcarry failed for p={p}")

        add_counts = add_cases[0]
        pair_counts = pair_cases[0]
        y_counts = y_cases[0]
        optimized_counts = max(
            optimized_cases, key=lambda case: case["phase_oracle_cz_terms"]
        )
        if not any(
            not case["phase_before_correction_global"] for case in optimized_cases
        ):
            raise AssertionError("deferred phase correction was never nontrivial")
        for cases, keys in (
            (add_cases, ("toffoli", "cnot", "standalone_peak_live_qubits")),
            (pair_cases, ("forward_counts", "both_directions")),
            (y_cases, ("toffoli", "cnot", "standalone_peak_live_qubits")),
            (optimized_cases, (
                "toffoli", "x_measurements", "deferred_phase_records",
                "standalone_peak_live_qubits", "phase_oracle_toffoli",
                "phase_oracle_x_measurements", "phase_oracle_peak_live_qubits",
                "combined_peak_live_qubits", "total_toffoli",
            )),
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
            "optimized_select_mcarry": {
                "multipliers_checked": [1, 3],
                "all_x_sign_unit_cases_checked_per_multiplier": 6 * p,
                "measurement_branches_per_multiplier": 10,
                "all_outputs_exact_mod_p": True,
                "deferred_phase_oracle_matches_independent_truth_table": True,
                "deferred_phase_correction_removes_relative_phase": True,
                "some_branches_require_deferred_phase": True,
                "phase_records": optimized_counts["deferred_phase_records"],
                "forward_toffoli": optimized_counts["toffoli"],
                "x_measurements": optimized_counts["x_measurements"],
                "standalone_peak_live_qubits": optimized_counts["standalone_peak_live_qubits"],
                "temporary_workspace_peak": optimized_counts["temporary_workspace_peak"],
                "phase_oracle": {
                    "architecture": (
                        "split unary iteration: low-address one-hot QROM plus "
                        "high-address/sign/unit unary tree"
                    ),
                    "low_address_bits": optimized_counts["phase_oracle_low_address_bits"],
                    "high_control_bits": optimized_counts["phase_oracle_high_control_bits"],
                    "onehot_qubits": optimized_counts["phase_oracle_onehot_qubits"],
                    "toffoli": optimized_counts["phase_oracle_toffoli"],
                    "x_measurements": optimized_counts["phase_oracle_x_measurements"],
                    "conditional_cz_terms_max_over_tested_branches": optimized_counts["phase_oracle_cz_terms"],
                    "workspace_peak_qubits": optimized_counts["phase_oracle_workspace_peak"],
                    "peak_live_qubits": optimized_counts["phase_oracle_peak_live_qubits"],
                    "combined_peak_live_qubits": optimized_counts["combined_peak_live_qubits"],
                },
                "total_forward_toffoli_including_phase_oracle": optimized_counts["total_toffoli"],
                "total_x_measurements_including_phase_oracle": optimized_counts["total_x_measurements"],
                "reference_forward_toffoli": pair_counts["forward_counts"]["toffoli"],
                "forward_toffoli_reduction_percent": round(
                    100 * (pair_counts["forward_counts"]["toffoli"] - optimized_counts["toffoli"])
                    / pair_counts["forward_counts"]["toffoli"], 2
                ),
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
            "optimized_select_mcarry": (
                "Ports the paper's forward-only measured-carry schedule and records six "
                "deferred phase functions. The phase correction is synthesized as a generic "
                "split-unary QROM-style phase oracle and checked against an independent "
                "bit-sliced truth-table reference."
            ),
            "reference_vs_optimized": (
                "The modular-add/modular-negate circuit remains as a reversible baseline; "
                "the optimized select_mcarry is a forward-only measured-carry construction."
            ),
        },
        "toy_curves": curves,
        "limitations": [
            "Only the small toy fields F_13 and F_67 are tested; no 256-bit secp256k1 field circuit is compiled.",
            "The phase oracle uses a generic split-unary decomposition of a one-coordinate toy key; it is not the paper's specialized caterpillar tree over canonical two-coordinate Eisenstein residues.",
            "No point-addition accumulator, semiclassical QFT, or full Shor ECDLP circuit is included.",
            "Standalone workspace counts are not integrated point-addition-core peak-qubit estimates.",
            "No physical QPU, noise model, private-key search, Puzzle #71 candidate search, or transaction operation is performed.",
        ],
        "next_milestone": (
            "Port the paper's specialized caterpillar-tree phase oracle over canonical two-coordinate "
            "Eisenstein residues, then merge the conversion and sequential payload-read phase records "
            "before integrating the toy point-addition accumulator."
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
