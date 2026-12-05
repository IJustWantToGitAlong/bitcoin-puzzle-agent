"""Integrate toy Eisenstein QROM reads, six-unit selection, and group accumulation.

This exact small-field experiment combines:
* the published in-place Eisenstein descriptor conversion;
* separate reversible QROM reads for (x_T, beta*x_T) and (y_T, k_T, lambda*k_T);
* the measured-carry x-selection and its canonical-residue deferred phase oracle;
* controlled y-negation;
* pair-based unit selection in the toy cyclic group coordinate; and
* a reversible modular group-index accumulator.

The accumulator is stored as a scalar coordinate relative to a known toy
generator. Its result is cross-checked against affine elliptic-curve addition,
but this is NOT a reversible affine-coordinate point-addition circuit.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts.toy_eisenstein_pair_selection import (
        _deferred_phase_mask,
        _deferred_phase_value,
        modular_add,
        modular_negate,
        pair_selection_forward,
        pair_selection_inverse,
        select_mcarry,
    )
    from scripts.toy_eisenstein_paper_phase_oracle import paper_phase_oracle
    from scripts.toy_eisenstein_ring_qrom import (
        CURVES,
        minimum_norm_lift,
        point_add,
        point_for_digit,
        point_mul,
        unit_action_integer,
    )
    from scripts.toy_eisenstein_structured_conversion import (
        LaneCircuit,
        conversion_forward,
        conversion_inverse,
        reference_descriptor,
    )
except ModuleNotFoundError:
    from toy_eisenstein_pair_selection import (
        _deferred_phase_mask,
        _deferred_phase_value,
        modular_add,
        modular_negate,
        pair_selection_forward,
        pair_selection_inverse,
        select_mcarry,
    )
    from toy_eisenstein_paper_phase_oracle import paper_phase_oracle
    from toy_eisenstein_ring_qrom import (
        CURVES,
        minimum_norm_lift,
        point_add,
        point_for_digit,
        point_mul,
        unit_action_integer,
    )
    from toy_eisenstein_structured_conversion import (
        LaneCircuit,
        conversion_forward,
        conversion_inverse,
        reference_descriptor,
    )


BRANCH_MODES = (
    ("forced_zero", 0, 0),
    ("forced_one", 1, 0),
) + tuple(
    (f"seeded_common_outcomes:{seed}", None, seed)
    for seed in range(8)
)


def qrom_xor(
    circuit: LaneCircuit,
    address: list[int],
    targets: list[int],
    rows: list[tuple[int, int]],
) -> dict:
    """XOR a small table into target wires using clean equality-chain ancillas.

    This is a deliberately simple reversible QROM baseline. Each row computes
    an address-equality flag with a Toffoli ladder, XORs the row payload, then
    uncomputes the ladder. No measurement or deferred phase is used here.
    """
    if len(address) < 2:
        raise ValueError("QROM address must contain at least two bits")
    address_limit = 1 << len(address)
    seen = set()
    for key, value in rows:
        if key < 0 or key >= address_limit:
            raise ValueError("QROM row address is outside the address register")
        if key in seen:
            raise ValueError("QROM row addresses must be unique")
        if value < 0 or value >= (1 << len(targets)):
            raise ValueError("QROM payload does not fit target register")
        seen.add(key)

    scratch = circuit.alloc(len(address) - 1)
    start_toffoli = circuit.toffoli
    start_cnot = circuit.cnot
    start_x = circuit.x_count

    for key, value in rows:
        for bit, wire in enumerate(address):
            if not ((key >> bit) & 1):
                circuit.x(wire)

        circuit.ccx(address[0], address[1], scratch[0])
        for bit in range(2, len(address)):
            circuit.ccx(scratch[bit - 2], address[bit], scratch[bit - 1])
        equality = scratch[-1]

        for bit, target in enumerate(targets):
            if (value >> bit) & 1:
                circuit.cx(equality, target)

        for bit in reversed(range(2, len(address))):
            circuit.ccx(scratch[bit - 2], address[bit], scratch[bit - 1])
        circuit.ccx(address[0], address[1], scratch[0])

        for bit, wire in enumerate(address):
            if not ((key >> bit) & 1):
                circuit.x(wire)

    scratch_clean = all(circuit.wires[wire] == 0 for wire in scratch)
    circuit.free(scratch)
    if not scratch_clean:
        raise AssertionError("QROM equality-chain ancillas were not uncomputed")

    return {
        "rows": len(rows),
        "address_bits": len(address),
        "payload_bits": len(targets),
        "toffoli": circuit.toffoli - start_toffoli,
        "cnot": circuit.cnot - start_cnot,
        "x_gates": circuit.x_count - start_x,
        "scratch_qubits": len(scratch),
        "scratch_clean": scratch_clean,
    }


def build_toy_table(width: int) -> dict:
    """Build canonical-representative x/y and toy group-coordinate tables."""
    if width not in (2, 3):
        raise ValueError("only W=2 and W=3 toy curves are supported")
    cfg = CURVES[width]
    modulus = 1 << width
    p = cfg["field_prime"]
    q = cfg["group_order"]
    beta = cfg["beta"]
    lam = cfg["lambda"]
    field_width = p.bit_length()
    group_width = q.bit_length()

    raw_pairs = [
        (a, b)
        for a in range(modulus)
        for b in range(modulus)
    ]
    references = [reference_descriptor(pair, width) for pair in raw_pairs]
    representatives = sorted({(item[0], item[1]) for item in references})
    representative_index = {
        representative: index
        for index, representative in enumerate(representatives)
    }

    xs = []
    beta_xs = []
    x_rows = []
    y_rows = []
    group_rows = []
    table_points = []
    for representative in representatives:
        lift = minimum_norm_lift(representative, width)
        point = point_for_digit(lift, cfg)
        if point is None:
            x_value = 0
            y_value = 0
            infinity = 1
        else:
            x_value, y_value = point
            infinity = 0
        beta_x_value = beta * x_value % p
        scalar = (lift[0] + lift[1] * lam) % q
        lambda_scalar = lam * scalar % q
        address = representative[0] | (representative[1] << width)
        x_payload = x_value | (beta_x_value << field_width)
        group_payload = (
            scalar
            | (lambda_scalar << group_width)
            | (infinity << (2 * group_width))
        )
        xs.append(x_value)
        beta_xs.append(beta_x_value)
        x_rows.append((address, x_payload))
        y_rows.append((address, y_value))
        group_rows.append((address, group_payload))
        table_points.append({
            "representative": list(representative),
            "lift": list(lift),
            "point": None if point is None else list(point),
            "x": x_value,
            "beta_x": beta_x_value,
            "y": y_value,
            "group_scalar": scalar,
            "lambda_group_scalar": lambda_scalar,
            "infinity": bool(infinity),
        })

    return {
        "config": cfg,
        "raw_pairs": raw_pairs,
        "references": references,
        "representatives": representatives,
        "representative_index": representative_index,
        "xs": xs,
        "beta_xs": beta_xs,
        "x_rows": x_rows,
        "y_rows": y_rows,
        "group_rows": group_rows,
        "table_points": table_points,
        "field_width": field_width,
        "group_width": group_width,
    }


class _Dot:
    """XOR of measured X-basis outcome masks selected by set bits of a value."""
    def __init__(self, masks: list[int]):
        self.masks = masks

    def __call__(self, value: int) -> int:
        parity = 0
        bit = 0
        while value:
            if value & 1:
                parity ^= self.masks[bit]
            value >>= 1
            bit += 1
        return parity


def _lane_aware_deferred_phase_mask(
    records: list, inputs: list[tuple[int, int, int]]
) -> int:
    """Build a lane mask from scalar carry dots and bit-sliced payload dots."""
    mask = 0
    for lane, (key, sign, unit) in enumerate(inputs):
        parity = 0
        for dot, value_function in records:
            value = dot(value_function(key, sign, unit))
            if isinstance(dot, _Dot):
                parity ^= (value >> lane) & 1
            else:
                parity ^= value
        if parity:
            mask |= 1 << lane
    return mask


def _lane_aware_deferred_phase_value(
    records: list, inputs: list[tuple[int, int, int]],
    key: int, sign: int, unit: int
) -> int:
    """Return the descriptor's scalar phase, sampling its repeated lane group."""
    lane = next(
        (index for index, item in enumerate(inputs)
         if item == (key, sign, unit)),
        None,
    )
    if lane is None:
        return 0
    parity = 0
    for dot, value_function in records:
        value = dot(value_function(key, sign, unit))
        if isinstance(dot, _Dot):
            parity ^= (value >> lane) & 1
        else:
            parity ^= value
    return parity


def _phase_alignment(mask: int, expected: int, all_lanes: int) -> dict:
    difference = mask ^ expected
    return {
        "matches_up_to_global_phase": difference in (0, all_lanes),
        "phase_one_lanes": mask.bit_count(),
        "expected_one_lanes": expected.bit_count(),
        "mismatch_lanes": difference.bit_count(),
        # Report the first actual mismatching lane indices, not merely
        # mismatches among the first 32 lanes. The bit-sliced simulator often
        # places all discrepancies beyond lane 31, which made the old sample
        # misleadingly empty despite a nonzero mismatch count.
        "mismatch_sample": [
            index for index in range(all_lanes.bit_length())
            if (difference >> index) & 1
        ][:20],
    }


def run_case(
    width: int,
    *,
    force_outcome: int | None = None,
    seed: int = 0,
) -> dict:
    table = build_toy_table(width)
    cfg = table["config"]
    p = cfg["field_prime"]
    q = cfg["group_order"]
    beta = cfg["beta"]
    lam = cfg["lambda"]
    generator = cfg["generator"]
    curve_b = cfg["curve_b"]
    field_width = table["field_width"]
    group_width = table["group_width"]
    representatives = table["representatives"]
    representative_index = table["representative_index"]
    xs = table["xs"]
    beta_xs = table["beta_xs"]
    table_points = table["table_points"]

    raw_pairs = table["raw_pairs"]
    references = table["references"]
    lane_data = [
        (raw_pair, accumulator)
        for raw_pair in raw_pairs
        for accumulator in range(q)
    ]
    expanded_refs = [
        reference
        for reference in references
        for _ in range(q)
    ]
    inputs = [
        (representative_index[(reference[0], reference[1])],
         reference[2], reference[3])
        for reference in expanded_refs
    ]
    raw_a = [pair[0] for pair, _ in lane_data]
    raw_b = [pair[1] for pair, _ in lane_data]
    accumulator_before = [accumulator for _, accumulator in lane_data]
    lanes = len(lane_data)

    circuit = LaneCircuit(lanes, seed=seed, force_outcome=force_outcome)
    xa = circuit.load(raw_a, width)
    xb = circuit.load(raw_b, width)
    accumulator = circuit.load(accumulator_before, group_width)
    input_live = circuit.live
    freed_nonzero_by_stage = {"input_load": circuit.freed_nonzero}

    conversion_start = circuit.toffoli
    sign, j0, j1 = conversion_forward(circuit, xa, xb, width)
    conversion_forward_toffoli = circuit.toffoli - conversion_start
    freed_nonzero_by_stage["conversion_forward"] = circuit.freed_nonzero
    conversion_exact = (
        circuit.read(xa) == [reference[0] for reference in expanded_refs]
        and circuit.read(xb) == [reference[1] for reference in expanded_refs]
        and circuit.read([sign]) == [reference[2] for reference in expanded_refs]
        and circuit.read([j0]) == [int(reference[3] == 1) for reference in expanded_refs]
        and circuit.read([j1]) == [int(reference[3] == 2) for reference in expanded_refs]
    )

    # Sequential point-table reads: x/beta*x first, then y.
    dx, db = circuit.alloc(field_width), circuit.alloc(field_width)
    x_qrom = qrom_xor(circuit, xa + xb, dx + db, table["x_rows"])
    x_qrom_loaded = (
        circuit.read(dx) == [xs[key] for key, _, _ in inputs]
        and circuit.read(db) == [beta_xs[key] for key, _, _ in inputs]
    )
    y = circuit.alloc(field_width)
    y_qrom = qrom_xor(circuit, xa + xb, y, table["y_rows"])
    y_qrom_loaded = (
        circuit.read(y) == [table_points[key]["y"] for key, _, _ in inputs]
    )
    freed_nonzero_by_stage["x_y_qrom_load"] = circuit.freed_nonzero

    records = []
    selection_start = circuit.toffoli
    selection_measurements_start = circuit.measurements
    select_mcarry(
        circuit, dx, db, j0, j1, p, field_width,
        xs, beta_xs, records,
    )
    selection_toffoli = circuit.toffoli - selection_start
    selection_measurements = circuit.measurements - selection_measurements_start
    freed_nonzero_by_stage["select_mcarry"] = circuit.freed_nonzero
    phase_after_select = circuit.phase_mask
    expected_after_select = _lane_aware_deferred_phase_mask(records, inputs)
    phase_alignment_by_stage = {
        "after_select_mcarry": _phase_alignment(
            phase_after_select, expected_after_select, circuit.all_lanes
        )
    }

    # Read the data map before X-basis measurement. The residual is compared
    # modulo p because the measured-carry representation may use a noncanonical
    # n-bit representative; its phase is corrected using the canonical residue.
    selected_x = circuit.read(dx)
    selected_residual_x = circuit.read(db)
    selected_x_exact = True
    residual_exact = True
    residual_raw_mismatches = []
    for lane, (key, sign_value, unit) in enumerate(inputs):
        x_value = xs[key]
        beta_x_value = beta_xs[key]
        expected_x = pow(beta, unit, p) * x_value % p
        expected_residual = (
            x_value if unit == 2 else (-x_value - beta_x_value) % p
        )
        if selected_x[lane] % p != expected_x:
            selected_x_exact = False
        if selected_residual_x[lane] % p != expected_residual:
            residual_exact = False

    def measured_b2x_value(key: int) -> int:
        value = (-xs[key] - beta_xs[key]) % p
        # The forward measured-carry network represents a zero b2x slot by p
        # (the n-bit one-based representative) rather than the all-zero word.
        return p if value == 0 else value

    def residual_value(key: int, sign_value: int, unit: int) -> int:
        return xs[key] if unit == 2 else measured_b2x_value(key)

    for lane, (key, sign_value, unit) in enumerate(inputs):
        expected_raw = residual_value(key, sign_value, unit)
        if selected_residual_x[lane] != expected_raw and len(residual_raw_mismatches) < 20:
            residual_raw_mismatches.append({
                "lane": lane, "key": key, "sign": sign_value, "unit": unit,
                "x": xs[key], "beta_x": beta_xs[key],
                "actual": selected_residual_x[lane], "expected": expected_raw,
            })

    db_masks = [circuit.measure_x(wire) for wire in db]
    records.append((_Dot(db_masks), residual_value))
    phase_after_db = circuit.phase_mask
    expected_after_db = _lane_aware_deferred_phase_mask(records, inputs)
    phase_alignment_by_stage["after_Db_measurement"] = _phase_alignment(
        phase_after_db, expected_after_db, circuit.all_lanes
    )

    # Controlled y negation, followed by a reversible toy group-coordinate
    # accumulator standing in for the affine point-addition core.
    y_negation_start = circuit.toffoli
    modular_negate(circuit, y, p, sign)
    y_negation_toffoli = circuit.toffoli - y_negation_start
    selected_y = circuit.read(y)

    group_scalar = circuit.alloc(group_width)
    lambda_scalar = circuit.alloc(group_width)
    infinity_wire = circuit.alloc(1)
    group_qrom = qrom_xor(
        circuit,
        xa + xb,
        group_scalar + lambda_scalar + infinity_wire,
        table["group_rows"],
    )
    group_qrom_loaded = (
        circuit.read(group_scalar) == [
            table_points[key]["group_scalar"] for key, _, _ in inputs
        ]
        and circuit.read(lambda_scalar) == [
            table_points[key]["lambda_group_scalar"] for key, _, _ in inputs
        ]
        and circuit.read(infinity_wire) == [
            int(table_points[key]["infinity"]) for key, _, _ in inputs
        ]
    )
    freed_nonzero_by_stage["group_qrom_load"] = circuit.freed_nonzero

    group_selection_start = circuit.toffoli
    pair_selection_forward(
        circuit, group_scalar, lambda_scalar, j0, j1, q
    )
    group_selection_toffoli = circuit.toffoli - group_selection_start

    group_sign_start = circuit.toffoli
    modular_negate(circuit, group_scalar, q, sign)
    group_sign_toffoli = circuit.toffoli - group_sign_start

    accumulator_start = circuit.toffoli
    modular_add(circuit, group_scalar, accumulator, q)
    accumulator_toffoli = circuit.toffoli - accumulator_start

    selected_scalar = circuit.read(group_scalar)
    selected_infinity = circuit.read(infinity_wire)
    accumulator_after = circuit.read(accumulator)
    phase_after_group_arithmetic = circuit.phase_mask
    phase_alignment_by_stage["after_group_arithmetic"] = _phase_alignment(
        phase_after_group_arithmetic, expected_after_db, circuit.all_lanes
    )

    selected_y_exact = True
    selected_scalar_exact = True
    infinity_exact = True
    accumulator_exact = True
    affine_addition_crosscheck = True
    multiples = [
        point_mul(k, generator, p, curve_b, q)
        for k in range(q)
    ]
    for lane, ((_, accumulator_in), (key, sign_value, unit)) in enumerate(
        zip(lane_data, inputs)
    ):
        point_row = table_points[key]
        expected_x = pow(beta, unit, p) * point_row["x"] % p
        expected_y = (
            point_row["y"]
            if sign_value == 0
            else (-point_row["y"]) % p
        )
        expected_infinity = int(point_row["infinity"])
        expected_scalar = (
            (-1 if sign_value else 1)
            * pow(lam, unit, q)
            * point_row["group_scalar"]
        ) % q
        expected_accumulator = (accumulator_in + expected_scalar) % q

        if selected_y[lane] % p != expected_y:
            selected_y_exact = False
        if selected_scalar[lane] != expected_scalar:
            selected_scalar_exact = False
        if selected_infinity[lane] != expected_infinity:
            infinity_exact = False
        if accumulator_after[lane] != expected_accumulator:
            accumulator_exact = False

        lift = tuple(point_row["lift"])
        transformed_digit = unit_action_integer(lift, 2 * unit + sign_value)
        expected_point = point_for_digit(transformed_digit, cfg)
        selected_point = (
            None if expected_infinity
            else (selected_x[lane] % p, selected_y[lane] % p)
        )
        if selected_point != expected_point:
            selected_y_exact = False

        affine_sum = point_add(
            multiples[accumulator_in],
            expected_point,
            p,
            curve_b,
        )
        if affine_sum != multiples[expected_accumulator]:
            affine_addition_crosscheck = False

    # Restore and clear the group-coordinate lookup; its output has already
    # been accumulated. The x/y payloads are instead measured and phase-fixed.
    group_sign_inverse_start = circuit.toffoli
    modular_negate(circuit, group_scalar, q, sign)
    group_sign_inverse_toffoli = circuit.toffoli - group_sign_inverse_start

    group_selection_inverse_start = circuit.toffoli
    pair_selection_inverse(
        circuit, group_scalar, lambda_scalar, j0, j1, q
    )
    group_selection_inverse_toffoli = circuit.toffoli - group_selection_inverse_start

    group_qrom_uncompute = qrom_xor(
        circuit,
        xa + xb,
        group_scalar + lambda_scalar + infinity_wire,
        table["group_rows"],
    )
    group_payloads_zero = (
        circuit.read(group_scalar) == [0] * lanes
        and circuit.read(lambda_scalar) == [0] * lanes
        and circuit.read(infinity_wire) == [0] * lanes
    )
    circuit.free(group_scalar + lambda_scalar + infinity_wire)
    freed_nonzero_by_stage["group_qrom_uncompute"] = circuit.freed_nonzero

    # The x and y QROM payloads are measured in X, exactly as the paper's
    # lookup_xy pattern. Their measurement phases are appended to the same
    # record list as select_mcarry's carry phases.
    def selected_x_value(key: int, sign_value: int, unit: int) -> int:
        if unit == 2:
            return measured_b2x_value(key)
        return xs[key] if unit == 0 else beta_xs[key]

    def selected_y_value(key: int, sign_value: int, unit: int) -> int:
        y_value = table_points[key]["y"]
        return y_value if sign_value == 0 else (-y_value) % p

    dx_masks = [circuit.measure_x(wire) for wire in dx]
    records.append((_Dot(dx_masks), selected_x_value))
    phase_after_dx = circuit.phase_mask
    expected_after_dx = _lane_aware_deferred_phase_mask(records, inputs)
    phase_alignment_by_stage["after_Dx_measurement"] = _phase_alignment(
        phase_after_dx, expected_after_dx, circuit.all_lanes
    )
    y_masks = [circuit.measure_x(wire) for wire in y]
    records.append((_Dot(y_masks), selected_y_value))
    freed_nonzero_by_stage["x_y_payload_measurements"] = circuit.freed_nonzero

    phase_before = circuit.phase_mask
    phase_before_global = phase_before in (0, circuit.all_lanes)
    expected_correction = _lane_aware_deferred_phase_mask(records, inputs)
    phase_alignment_by_stage["before_combined_oracle"] = _phase_alignment(
        phase_before, expected_correction, circuit.all_lanes
    )

    def phase_function(pair, sign_value: int, unit: int) -> int:
        key = representative_index.get(tuple(pair))
        if key is None:
            return 0
        return _lane_aware_deferred_phase_value(
            records, inputs, key, sign_value, unit
        )

    phase_stats = paper_phase_oracle(
        circuit, xa, xb, sign, j0, j1, width, phase_function
    )
    actual_correction = circuit.phase_mask ^ phase_before
    phase_oracle_matches = (
        (actual_correction ^ expected_correction) in (0, circuit.all_lanes)
    )
    phase_after_oracle_global = circuit.phase_mask in (0, circuit.all_lanes)
    freed_nonzero_by_stage["combined_phase_oracle"] = circuit.freed_nonzero

    conversion_inverse_start = circuit.toffoli
    conversion_inverse(circuit, xa, xb, sign, j0, j1, width)
    conversion_inverse_toffoli = circuit.toffoli - conversion_inverse_start
    input_restored = circuit.read(xa) == raw_a and circuit.read(xb) == raw_b
    phase_after_all_global = circuit.phase_mask in (0, circuit.all_lanes)

    cleanup_diagnostics = {
        "group_qrom_payloads_zero": group_payloads_zero,
        "qrom_scratch_clean": {
            "x_load": x_qrom["scratch_clean"],
            "y_load": y_qrom["scratch_clean"],
            "group_load": group_qrom["scratch_clean"],
            "group_uncompute": group_qrom_uncompute["scratch_clean"],
        },
        "freed_nonzero_qubits": circuit.freed_nonzero,
        "final_live_qubits": circuit.live,
        "expected_persistent_live_qubits": input_live,
        "freed_nonzero_by_stage": freed_nonzero_by_stage,
        "phase_alignment_by_stage": phase_alignment_by_stage,
        "residual_raw_mismatch_count": sum(
            1 for lane, (key, sign_value, unit) in enumerate(inputs)
            if selected_residual_x[lane] != residual_value(key, sign_value, unit)
        ),
        "residual_raw_mismatch_examples": residual_raw_mismatches,
    }
    ancillas_clean = (
        group_payloads_zero
        and all(cleanup_diagnostics["qrom_scratch_clean"].values())
        and circuit.freed_nonzero == 0
        and circuit.live == input_live
    )

    return {
        "width": width,
        "field_prime": p,
        "group_order": q,
        "beta": beta,
        "lambda": lam,
        "raw_residues": len(raw_pairs),
        "canonical_representatives": len(representatives),
        "accumulator_states": q,
        "basis_lanes_checked": lanes,
        "measurement_branches": len(BRANCH_MODES),
        "branch_mode": (
            "forced_zero" if force_outcome == 0
            else "forced_one" if force_outcome == 1
            else "seeded_common_outcomes"
        ),
        "branch_seed": seed,
        "forced_outcome": force_outcome,
        "conversion_map_exact": conversion_exact,
        "x_qrom_payload_exact": x_qrom_loaded,
        "y_qrom_payload_exact": y_qrom_loaded,
        "group_qrom_payload_exact": group_qrom_loaded,
        "x_selection_exact": selected_x_exact,
        "x_residual_exact_mod_p": residual_exact,
        "residual_raw_mismatch_count": sum(
            1 for lane, (key, sign_value, unit) in enumerate(inputs)
            if selected_residual_x[lane] != residual_value(key, sign_value, unit)
        ),
        "residual_raw_mismatch_examples": residual_raw_mismatches,
        "measured_canonical_zero_slots_use_p": True,
        "controlled_y_negation_exact": selected_y_exact,
        "group_unit_selection_exact": selected_scalar_exact,
        "identity_flag_exact": infinity_exact,
        "group_index_accumulator_exact": accumulator_exact,
        "affine_point_addition_crosscheck_exact": affine_addition_crosscheck,
        "deferred_phase_oracle_matches_truth_table": phase_oracle_matches,
        "deferred_phase_removed": phase_after_oracle_global,
        "deferred_phase_oracle_calls": 1,
        "deferred_phase_records": len(records),
        "x_y_payloads_measured_in_x_basis": True,
        "group_qrom_payloads_uncomputed": group_payloads_zero,
        "inverse_restores_raw_residues": input_restored,
        "all_final_phases_global": phase_after_all_global,
        "all_internal_ancillas_clean": ancillas_clean,
        "phase_before_correction_global": phase_before_global,
        "phase_correction_lanes": expected_correction.bit_count(),
        "phase_oracle": phase_stats,
        "cleanup_diagnostics": cleanup_diagnostics,
        "resources": {
            "conversion_forward_toffoli": conversion_forward_toffoli,
            "x_qrom_toffoli": x_qrom["toffoli"],
            "y_qrom_toffoli": y_qrom["toffoli"],
            "select_mcarry_toffoli": selection_toffoli,
            "paper_phase_oracle_toffoli": phase_stats["toffoli"],
            "controlled_y_negation_toffoli": y_negation_toffoli,
            "group_qrom_toffoli": group_qrom["toffoli"],
            "group_unit_selection_toffoli": group_selection_toffoli,
            "group_sign_negation_toffoli": group_sign_toffoli,
            "group_index_accumulator_toffoli": accumulator_toffoli,
            "group_sign_uncompute_toffoli": group_sign_inverse_toffoli,
            "group_unit_uncompute_toffoli": group_selection_inverse_toffoli,
            "group_qrom_uncompute_toffoli": group_qrom_uncompute["toffoli"],
            "conversion_inverse_toffoli": conversion_inverse_toffoli,
            "payload_x_measurements": 3 * field_width,
            "deferred_phase_records": len(records),
            "deferred_phase_oracle_calls": 1,
            "total_toffoli": circuit.toffoli,
            "total_x_measurements": circuit.measurements,
            "peak_live_qubits": circuit.peak_live,
            "persistent_live_qubits": circuit.live,
        },
    }


def build_report() -> dict:
    curves = {}
    for width in (2, 3):
        cases = [
            run_case(width, force_outcome=forced, seed=seed)
            for _, forced, seed in BRANCH_MODES
        ]
        checks = (
            "conversion_map_exact",
            "x_qrom_payload_exact",
            "y_qrom_payload_exact",
            "group_qrom_payload_exact",
            "x_selection_exact",
            "x_residual_exact_mod_p",
            "controlled_y_negation_exact",
            "group_unit_selection_exact",
            "identity_flag_exact",
            "group_index_accumulator_exact",
            "affine_point_addition_crosscheck_exact",
            "deferred_phase_oracle_matches_truth_table",
            "deferred_phase_removed",
            "x_y_payloads_measured_in_x_basis",
            "group_qrom_payloads_uncomputed",
            "inverse_restores_raw_residues",
            "all_final_phases_global",
            "all_internal_ancillas_clean",
        )
        failed_cases = [
            {
                "branch": case["branch_mode"],
                "failed_checks": [key for key in checks if not case[key]],
                "cleanup": case["cleanup_diagnostics"],
            }
            for case in cases
            if not all(case[key] for key in checks)
        ]
        if failed_cases:
            raise AssertionError(
                f"integrated point-selection/accumulator failed at W={width}: "
                f"{failed_cases[:3]}"
            )
        if any(case["deferred_phase_oracle_calls"] != 1 for case in cases):
            raise AssertionError("the integrated lookup must use exactly one deferred phase oracle")

        resource_keys = tuple(cases[0]["resources"])
        if any(
            any(case["resources"][key] != cases[0]["resources"][key]
                for key in resource_keys)
            for case in cases[1:]
        ):
            raise AssertionError("integrated resource counts changed across measurement branches")
        if not any(not case["phase_before_correction_global"] for case in cases):
            raise AssertionError("test branches did not exercise a nontrivial deferred phase")

        representative = max(cases, key=lambda case: case["phase_correction_lanes"])
        field_width = CURVES[width]["field_prime"].bit_length()
        group_width = CURVES[width]["group_order"].bit_length()
        curves[str(width)] = {
            "field_prime": representative["field_prime"],
            "group_order": representative["group_order"],
            "beta": representative["beta"],
            "lambda": representative["lambda"],
            "raw_residues": representative["raw_residues"],
            "canonical_representatives": representative["canonical_representatives"],
            "accumulator_states": representative["accumulator_states"],
            "basis_lanes_checked_per_branch": representative["basis_lanes_checked"],
            "measurement_branches_checked": len(cases),
            "all_conversion_maps_exact": True,
            "all_x_qrom_payloads_exact": True,
            "all_y_qrom_payloads_exact": True,
            "all_group_qrom_payloads_exact": True,
            "all_x_unit_selections_exact": True,
            "all_x_residuals_exact_mod_p": True,
            "all_deferred_phases_corrected": True,
            "one_combined_deferred_phase_oracle_per_run": True,
            "all_controlled_y_negations_exact": True,
            "all_group_unit_selections_exact": True,
            "all_identity_flags_exact": True,
            "all_group_index_accumulations_exact": True,
            "all_affine_point_addition_crosschecks_exact": True,
            "all_x_y_payloads_measured_in_x_basis": True,
            "all_group_qrom_payloads_uncomputed": True,
            "all_raw_residues_restored": True,
            "all_final_phases_global": True,
            "all_internal_ancillas_clean": True,
            "x_qrom": {
                "rows": len(representatives),
                "address_bits": 2 * width,
                "payload_bits": 2 * field_width,
                "toffoli": representative["resources"]["x_qrom_toffoli"],
            },
            "y_qrom": {
                "rows": len(representatives),
                "address_bits": 2 * width,
                "payload_bits": field_width,
                "toffoli": representative["resources"]["y_qrom_toffoli"],
            },
            "group_qrom": {
                "rows": len(representatives),
                "address_bits": 2 * width,
                "payload_bits": 2 * group_width + 1,
                "toffoli": representative["resources"]["group_qrom_toffoli"],
                "uncompute_toffoli": representative["resources"]["group_qrom_uncompute_toffoli"],
            },
            "deferred_phase_oracle_calls": 1,
            "deferred_phase_records": representative["deferred_phase_records"],
            "resources": representative["resources"],
            "branch_modes": [mode for mode, _, _ in BRANCH_MODES],
        }

    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "exact small-field integration of canonical Eisenstein conversion, "
            "separate x/y/group QROM reads, measured-carry unit selection, "
            "X-basis measurement of x/y payloads, one combined deferred phase "
            "oracle, controlled y-negation and a reversible toy group-index "
            "accumulator; affine point addition is an independent classical "
            "cross-check; no physical QPU execution"
        ),
        "paper_reference": {
            "arxiv": "https://arxiv.org/abs/2611.31585",
            "reference_code": (
                "https://github.com/a85tract/secp256k1-shor-runs/blob/main/src/o1/hexwin_add.py"
            ),
        },
        "method": {
            "qrom": (
                "three separate XOR-QROM reads over the canonical (a,b) address: "
                "(x_T,beta*x_T), y_T, and (k_T,lambda*k_T,infinity)"
            ),
            "x_selection": (
                "paper forward-only select_mcarry; the residual Db is X-measured "
                "immediately and Dx is X-measured after the accumulator operation"
            ),
            "y_selection": (
                "controlled modular y-negation; Dy is X-measured after the "
                "accumulator operation"
            ),
            "phase_correction": (
                "carry records from select_mcarry and X-basis measurement records "
                "for Db, Dx and Dy are combined into one canonical-residue "
                "caterpillar phase oracle"
            ),
            "group_selection": (
                "the same pair identity over the toy group order q, using "
                "lambda^2=-lambda-1, followed by controlled sign negation"
            ),
            "accumulator": (
                "reversible modular addition of the selected group scalar into "
                "an accumulator modulo q; affine EC addition is checked independently"
            ),
            "qrom_synthesis": (
                "clean equality-chain Toffoli ladder per row; x/y payloads are "
                "measurement-uncomputed with the combined phase oracle; the group "
                "scalar payload is reversibly uncomputed"
            ),
        },
        "zero_digit_policy": (
            "The exact zero Eisenstein representative maps to the point at infinity "
            "and is carried with an explicit infinity flag in the group QROM. "
            "This intentionally tests identity handling; it differs from the "
            "existing ring-QROM report's special nonzero lift for the zero residue."
        ),
        "toy_curves": curves,
        "limitations": [
            "Only W=2 and W=3 toy curves over F_13 and F_67 are exhaustively tested.",
            "The group-index accumulator is an isomorphic cyclic-group representation; "
            "the affine point_add routine is a classical cross-check, not a reversible "
            "affine-coordinate point-addition circuit.",
            "The QROM tables are tiny toy tables and do not contain secp256k1 points.",
            "The equality-chain QROM is a correctness baseline, not the paper's "
            "resource-optimized unary-iteration QROM.",
            "The measurement-branch simulator is bit-sliced and phase-aware, not a "
            "general noisy state-vector simulator.",
            "No complete Shor ECDLP circuit, Grover oracle, Puzzle #71 search, "
            "private-key generation, transaction, or physical QPU job is included.",
        ],
        "next_milestone": (
            "Replace the cyclic group-index accumulator with a reversible affine "
            "point-addition core over the toy fields, consuming the x/y payloads "
            "before X-basis measurement and explicitly handling identity, doubling, "
            "inverse-point and zero-y cases."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=Path("reports/toy_eisenstein_point_accumulator.json"),
    )
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "widths": list(report["toy_curves"]),
        "w2_lanes": report["toy_curves"]["2"]["basis_lanes_checked_per_branch"],
        "w3_lanes": report["toy_curves"]["3"]["basis_lanes_checked_per_branch"],
        "w2_toffoli": report["toy_curves"]["2"]["resources"]["total_toffoli"],
        "w3_toffoli": report["toy_curves"]["3"]["resources"]["total_toffoli"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
