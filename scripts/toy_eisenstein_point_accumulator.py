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
    y_group_rows = []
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
        y_group_payload = (
            y_value
            | (scalar << field_width)
            | (lambda_scalar << (field_width + group_width))
            | (infinity << (field_width + 2 * group_width))
        )
        xs.append(x_value)
        beta_xs.append(beta_x_value)
        x_rows.append((address, x_payload))
        y_group_rows.append((address, y_group_payload))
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
        "y_group_rows": y_group_rows,
        "table_points": table_points,
        "field_width": field_width,
        "group_width": group_width,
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

    dx, db = circuit.alloc(field_width), circuit.alloc(field_width)
    x_qrom = qrom_xor(circuit, xa + xb, dx + db, table["x_rows"])
    freed_nonzero_by_stage["x_qrom_load"] = circuit.freed_nonzero
    x_qrom_loaded = (
        circuit.read(dx) == [xs[key] for key, _, _ in inputs]
        and circuit.read(db) == [beta_xs[key] for key, _, _ in inputs]
    )

    selection_start = circuit.toffoli
    selection_measurements_start = circuit.measurements
    records = []
    select_mcarry(
        circuit, dx, db, j0, j1, p, field_width,
        xs, beta_xs, records,
    )
    selection_toffoli = circuit.toffoli - selection_start
    selection_measurements = circuit.measurements - selection_measurements_start
    freed_nonzero_by_stage["select_mcarry"] = circuit.freed_nonzero

    phase_before = circuit.phase_mask
    phase_before_global = phase_before in (0, circuit.all_lanes)
    expected_correction = _deferred_phase_mask(records, inputs)

    def phase_function(pair, sign_value: int, unit: int) -> int:
        key = representative_index.get(tuple(pair))
        if key is None:
            return 0
        return _deferred_phase_value(records, key, sign_value, unit)

    phase_stats = paper_phase_oracle(
        circuit, xa, xb, sign, j0, j1, width, phase_function
    )
    actual_correction = circuit.phase_mask ^ phase_before
    phase_oracle_matches = (
        (actual_correction ^ expected_correction) in (0, circuit.all_lanes)
    )
    phase_after_oracle_global = circuit.phase_mask in (0, circuit.all_lanes)
    freed_nonzero_by_stage["phase_oracle"] = circuit.freed_nonzero

    y = circuit.alloc(field_width)
    group_scalar = circuit.alloc(group_width)
    lambda_scalar = circuit.alloc(group_width)
    infinity_wire = circuit.alloc(1)
    y_qrom = qrom_xor(
        circuit,
        xa + xb,
        y + group_scalar + lambda_scalar + infinity_wire,
        table["y_group_rows"],
    )
    freed_nonzero_by_stage["y_group_qrom_load"] = circuit.freed_nonzero
    y_qrom_loaded = (
        circuit.read(y) == [
            table["table_points"][key]["y"] for key, _, _ in inputs
        ]
        and circuit.read(group_scalar) == [
            table["table_points"][key]["group_scalar"] for key, _, _ in inputs
        ]
        and circuit.read(lambda_scalar) == [
            table["table_points"][key]["lambda_group_scalar"] for key, _, _ in inputs
        ]
        and circuit.read(infinity_wire) == [
            int(table["table_points"][key]["infinity"]) for key, _, _ in inputs
        ]
    )

    y_negation_start = circuit.toffoli
    modular_negate(circuit, y, p, sign)
    y_negation_toffoli = circuit.toffoli - y_negation_start
    freed_nonzero_by_stage["y_negation"] = circuit.freed_nonzero

    # The selected point coordinates are outputs; copy y/infinity before
    # uncomputing the y/group QROM payload registers.
    y_output = circuit.alloc(field_width)
    infinity_output = circuit.alloc(1)
    for source, target in zip(y, y_output):
        circuit.cx(source, target)
    circuit.cx(infinity_wire, infinity_output[0])

    group_selection_start = circuit.toffoli
    pair_selection_forward(
        circuit, group_scalar, lambda_scalar, j0, j1, q
    )
    group_selection_toffoli = circuit.toffoli - group_selection_start
    freed_nonzero_by_stage["group_unit_selection"] = circuit.freed_nonzero

    group_sign_start = circuit.toffoli
    modular_negate(circuit, group_scalar, q, sign)
    group_sign_toffoli = circuit.toffoli - group_sign_start
    freed_nonzero_by_stage["group_sign"] = circuit.freed_nonzero

    accumulator_start = circuit.toffoli
    modular_add(circuit, group_scalar, accumulator, q)
    accumulator_toffoli = circuit.toffoli - accumulator_start
    freed_nonzero_by_stage["accumulator_add"] = circuit.freed_nonzero

    selected_x = circuit.read(dx)
    selected_residual_x = circuit.read(db)
    selected_y = circuit.read(y_output)
    selected_scalar = circuit.read(group_scalar)
    selected_infinity = circuit.read(infinity_output)
    accumulator_after = circuit.read(accumulator)

    selected_x_exact = True
    selected_y_exact = True
    selected_scalar_exact = True
    residual_exact = True
    accumulator_exact = True
    affine_addition_crosscheck = True

    multiples = [
        point_mul(k, generator, p, curve_b, q)
        for k in range(q)
    ]
    for lane, ((_, accumulator_in), (key, sign_value, unit)) in enumerate(
        zip(lane_data, inputs)
    ):
        point_row = table["table_points"][key]
        x_value = point_row["x"]
        beta_x_value = point_row["beta_x"]
        third_value = (-x_value - beta_x_value) % p
        expected_x = pow(beta, unit, p) * x_value % p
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

        if selected_x[lane] != expected_x:
            selected_x_exact = False
        if selected_y[lane] != expected_y or selected_infinity[lane] != expected_infinity:
            selected_y_exact = False
        if selected_scalar[lane] != expected_scalar:
            selected_scalar_exact = False
        expected_residual = x_value if unit == 2 else third_value
        if selected_residual_x[lane] % p != expected_residual:
            residual_exact = False
        if accumulator_after[lane] != expected_accumulator:
            accumulator_exact = False

        lift = tuple(point_row["lift"])
        transformed_digit = unit_action_integer(lift, 2 * unit + sign_value)
        expected_point = point_for_digit(transformed_digit, cfg)
        selected_point = (
            None if expected_infinity
            else (selected_x[lane], selected_y[lane])
        )
        if selected_point != expected_point:
            selected_y_exact = False

        affine_sum = point_add(
            multiples[accumulator_in],
            expected_point,
            p,
            curve_b,
        )
        indexed_sum = multiples[expected_accumulator]
        if affine_sum != indexed_sum:
            affine_addition_crosscheck = False

    group_sign_inverse_start = circuit.toffoli
    modular_negate(circuit, group_scalar, q, sign)
    group_sign_inverse_toffoli = circuit.toffoli - group_sign_inverse_start
    freed_nonzero_by_stage["group_sign_inverse"] = circuit.freed_nonzero

    group_selection_inverse_start = circuit.toffoli
    pair_selection_inverse(
        circuit, group_scalar, lambda_scalar, j0, j1, q
    )
    group_selection_inverse_toffoli = circuit.toffoli - group_selection_inverse_start
    freed_nonzero_by_stage["group_unit_inverse"] = circuit.freed_nonzero

    y_negation_inverse_start = circuit.toffoli
    modular_negate(circuit, y, p, sign)
    y_negation_inverse_toffoli = circuit.toffoli - y_negation_inverse_start
    freed_nonzero_by_stage["y_negation_inverse"] = circuit.freed_nonzero

    y_qrom_uncompute = qrom_xor(
        circuit,
        xa + xb,
        y + group_scalar + lambda_scalar + infinity_wire,
        table["y_group_rows"],
    )
    freed_nonzero_by_stage["y_group_qrom_uncompute"] = circuit.freed_nonzero
    payload_zero_by_register = {
        "y": circuit.read(y) == [0] * lanes,
        "group_scalar": circuit.read(group_scalar) == [0] * lanes,
        "lambda_scalar": circuit.read(lambda_scalar) == [0] * lanes,
        "infinity": circuit.read(infinity_wire) == [0] * lanes,
    }
    payloads_zero = all(payload_zero_by_register.values())

    conversion_inverse_start = circuit.toffoli
    conversion_inverse(circuit, xa, xb, sign, j0, j1, width)
    freed_nonzero_by_stage["conversion_inverse"] = circuit.freed_nonzero
    conversion_inverse_toffoli = circuit.toffoli - conversion_inverse_start

    input_restored = circuit.read(xa) == raw_a and circuit.read(xb) == raw_b
    phase_after_all_global = circuit.phase_mask in (0, circuit.all_lanes)
    expected_live = input_live + 3 * field_width + 1
    circuit.free(y + group_scalar + lambda_scalar + infinity_wire)
    freed_nonzero_by_stage["y_group_payload_free"] = circuit.freed_nonzero
    cleanup_diagnostics = {
        "y_group_payload_zero_by_register": payload_zero_by_register,
        "qrom_scratch_clean": {
            "x_load": x_qrom["scratch_clean"],
            "y_load": y_qrom["scratch_clean"],
            "y_uncompute": y_qrom_uncompute["scratch_clean"],
        },
        "freed_nonzero_qubits": circuit.freed_nonzero,
        "final_live_qubits": circuit.live,
        "expected_persistent_live_qubits": expected_live,
        "retained_x_pair_output_qubits": len(dx) + len(db),
        "retained_y_output_qubits": len(y_output),
        "retained_infinity_output_qubits": len(infinity_output),
        "freed_nonzero_by_stage": freed_nonzero_by_stage,
    }
    ancillas_clean = (
        payloads_zero
        and all(cleanup_diagnostics["qrom_scratch_clean"].values())
        and circuit.freed_nonzero == 0
        and circuit.live == expected_live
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
        "y_group_qrom_payload_exact": y_qrom_loaded,
        "x_selection_exact": selected_x_exact,
        "x_residual_exact": residual_exact,
        "deferred_phase_oracle_matches_truth_table": phase_oracle_matches,
        "deferred_phase_removed": phase_after_oracle_global,
        "controlled_y_negation_exact": selected_y_exact,
        "group_unit_selection_exact": selected_scalar_exact,
        "group_index_accumulator_exact": accumulator_exact,
        "affine_point_addition_crosscheck_exact": affine_addition_crosscheck,
        "inverse_restores_raw_residues": input_restored,
        "all_final_phases_global": phase_after_all_global,
        "all_internal_ancillas_clean": ancillas_clean,
        "x_pair_retained_as_output": True,
        "selected_point_outputs_exact": selected_y_exact,
        "cleanup_diagnostics": cleanup_diagnostics,
        "phase_before_correction_global": phase_before_global,
        "phase_correction_lanes": expected_correction.bit_count(),
        "phase_oracle": phase_stats,
        "resources": {
            "conversion_forward_toffoli": conversion_forward_toffoli,
            "x_qrom_toffoli": x_qrom["toffoli"],
            "select_mcarry_toffoli": selection_toffoli,
            "paper_phase_oracle_toffoli": phase_stats["toffoli"],
            "y_group_qrom_toffoli": y_qrom["toffoli"],
            "controlled_y_negation_toffoli": y_negation_toffoli,
            "group_unit_selection_toffoli": group_selection_toffoli,
            "group_sign_negation_toffoli": group_sign_toffoli,
            "group_index_accumulator_toffoli": accumulator_toffoli,
            "group_sign_uncompute_toffoli": group_sign_inverse_toffoli,
            "group_unit_uncompute_toffoli": group_selection_inverse_toffoli,
            "y_negation_uncompute_toffoli": y_negation_inverse_toffoli,
            "y_group_qrom_uncompute_toffoli": y_qrom_uncompute["toffoli"],
            "conversion_inverse_toffoli": conversion_inverse_toffoli,
            "retained_x_pair_output_qubits": len(dx) + len(db),
            "retained_y_output_qubits": len(y_output),
            "retained_infinity_output_qubits": len(infinity_output),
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
            "y_group_qrom_payload_exact",
            "x_selection_exact",
            "x_residual_exact",
            "deferred_phase_oracle_matches_truth_table",
            "deferred_phase_removed",
            "controlled_y_negation_exact",
            "group_unit_selection_exact",
            "group_index_accumulator_exact",
            "affine_point_addition_crosscheck_exact",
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
            "all_y_group_qrom_payloads_exact": True,
            "all_x_unit_selections_exact": True,
            "all_deferred_phases_corrected": True,
            "all_controlled_y_negations_exact": True,
            "all_group_unit_selections_exact": True,
            "all_group_index_accumulations_exact": True,
            "all_affine_point_addition_crosschecks_exact": True,
            "all_raw_residues_restored": True,
            "all_final_phases_global": True,
            "all_internal_ancillas_clean": True,
            "x_pair_retained_as_output": True,
            "selected_point_outputs_exact": True,
            "x_qrom": {
                "rows": len(representatives),
                "address_bits": 2 * width,
                "payload_bits": 2 * CURVES[width]["field_prime"].bit_length(),
                "toffoli": representative["resources"]["x_qrom_toffoli"],
            },
            "y_group_qrom": {
                "rows": len(representatives),
                "address_bits": 2 * width,
                "payload_bits": (
                    CURVES[width]["field_prime"].bit_length()
                    + 2 * CURVES[width]["group_order"].bit_length()
                    + 1
                ),
                "toffoli": representative["resources"]["y_group_qrom_toffoli"],
            },
            "resources": representative["resources"],
            "branch_modes": [mode for mode, _, _ in BRANCH_MODES],
        }

    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "exact small-field integration of canonical Eisenstein conversion, "
            "separate x/y-group QROM reads, measured-carry unit selection, "
            "controlled y-negation and a reversible toy group-index accumulator; "
            "affine point addition is an independent classical cross-check; "
            "no physical QPU execution"
        ),
        "paper_reference": {
            "arxiv": "https://arxiv.org/abs/2611.31585",
            "reference_code": (
                "https://github.com/a85tract/secp256k1-shor-runs/blob/main/src/o1/hexwin_add.py"
            ),
        },
        "method": {
            "qrom": (
                "two separate XOR-QROM reads over the canonical (a,b) address: "
                "(x_T,beta*x_T) is transformed and retained as the x-pair output; "
                "(y_T,k_T,lambda*k_T,infinity) is read, y/infinity are copied to "
                "point outputs, and the remaining y/group payload is uncomputed"
            ),
            "x_selection": (
                "paper forward-only select_mcarry plus the canonical-residue "
                "caterpillar phase oracle; selected x/residual pair is retained as output"
            ),
            "y_selection": "controlled modular y-negation using the descriptor sign bit",
            "group_selection": (
                "the same pair identity over the toy group order q, using "
                "lambda^2=-lambda-1, followed by controlled sign negation"
            ),
            "accumulator": (
                "reversible modular addition of the selected group scalar into "
                "an accumulator modulo q; affine EC addition is checked independently"
            ),
            "qrom_synthesis": (
                "clean equality-chain Toffoli ladder per row; no measurement-based "
                "QROM cleanup and no hardware routing"
            ),
        },
        "zero_digit_policy": (
            "The exact zero Eisenstein representative maps to the point at infinity "
            "and is carried with an explicit infinity flag. This intentionally tests "
            "identity handling; it differs from the existing ring-QROM report's "
            "special nonzero lift for the zero residue."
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
            "The forward-only x-selection pair is retained as output; it is not "
            "uncomputed because the reference inverse leaves a nonzero carry ancilla "
            "for the noncanonical residual representation.",
            "The measurement-branch simulator is bit-sliced and phase-aware, not a "
            "general noisy state-vector simulator.",
            "No complete Shor ECDLP circuit, Grover oracle, Puzzle #71 search, "
            "private-key generation, transaction, or physical QPU job is included.",
        ],
        "next_milestone": (
            "Feed the retained x-pair, copied y coordinate and infinity flag into a "
            "reversible affine point-addition circuit over the toy fields, including "
            "identity, doubling, inverse-point and zero-y cases; then compare that "
            "circuit against the cyclic-group accumulator baseline."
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
