"""Integrate the paper's canonical-residue phase oracle with toy Eisenstein conversion.

Exact small-width basis/phase checks only. The table values are toy field
payloads; this is not a full QROM point-addition or secp256k1 circuit.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from toy_eisenstein_pair_selection import (
    _deferred_phase_mask,
    _deferred_phase_value,
    _unary_iterate,
    select_mcarry,
)
from toy_eisenstein_structured_conversion import (
    LaneCircuit,
    conversion_forward,
    conversion_inverse,
    reference_descriptor,
)

FIELD_BY_WIDTH = {2: (13, 3), 3: (67, 29)}
BRANCH_MODES = (
    ("forced_zero", 0, 0),
    ("forced_one", 1, 0),
) + tuple((f"seeded_common_outcomes:{seed}", None, seed) for seed in range(8))


def _tree_stats(node) -> tuple[int, int]:
    if node[0] == "leaf":
        return 0, 1
    left = _tree_stats(node[2])
    right = _tree_stats(node[3])
    return 1 + left[0] + right[0], left[1] + right[1]


def _paper_phase_tree(width: int, xa: list[int], sign: int,
                      j0: int, j1: int):
    """Appendix-D phase tree over sign, unit bits, and canonical a-coordinate."""
    modulus = 1 << width

    def a_full(tag, valuation):
        bits = list(range(valuation + 2, width))

        def rec(index, a_value):
            if index == len(bits):
                return ("leaf", (tag, a_value, valuation))
            bit = bits[index]
            return (
                "br", xa[bit],
                rec(index + 1, a_value),
                rec(index + 1, a_value | (1 << bit)),
            )
        return rec(0, 1 << valuation)

    def a_tree(tag, valuation):
        if valuation == width:
            return ("leaf", (tag, 0, width))
        if valuation == width - 1:
            return (
                "br", xa[width - 1],
                a_tree(tag, width),
                ("leaf", (tag, modulus >> 1, width - 1)),
            )
        return (
            "br", xa[valuation],
            a_tree(tag, valuation + 1),
            a_full(tag, valuation),
        )

    def sj(sign_value):
        return (
            "br", j0,
            (
                "br", j1,
                a_tree((sign_value, 0), 0),
                a_tree((sign_value, 2), 0),
            ),
            a_tree((sign_value, 1), 0),
        )

    return ("br", sign, sj(0), sj(1))


def _iter_tree(circuit: LaneCircuit, control: int | None, node, callback) -> None:
    """Paper's measurement-assisted unary traversal of a binary decision tree."""
    if node[0] == "leaf":
        callback(control, node[1])
        return
    _, qubit, child_zero, child_one = node
    if control is None:
        _iter_tree(circuit, qubit, child_one, callback)
        circuit.x(qubit)
        _iter_tree(circuit, qubit, child_zero, callback)
        circuit.x(qubit)
    else:
        temporary = circuit.and_(control, qubit)
        _iter_tree(circuit, temporary, child_one, callback)
        circuit.cx(control, temporary)
        _iter_tree(circuit, temporary, child_zero, callback)
        outcome = circuit.measure_x(temporary)
        circuit.x(qubit)
        circuit.cz(control, qubit, condition=outcome)
        circuit.x(qubit)


def paper_phase_oracle(
    circuit: LaneCircuit,
    xa: list[int],
    xb: list[int],
    sign: int,
    j0: int,
    j1: int,
    width: int,
    phase_function,
) -> dict:
    """Port of Appendix D's one-hot b'' plus canonical a-caterpillar phase oracle."""
    onehot_width = width - 1
    onehot_count = 1 << onehot_width
    low_b_bits = xb[1:]
    onehot = circuit.alloc(onehot_count)
    base_live = circuit.live - onehot_count
    peak_before = circuit.peak_live
    toffoli_before = circuit.toffoli
    measurements_before = circuit.measurements
    cnot_before = circuit.cnot
    x_before = circuit.x_count

    _unary_iterate(
        circuit, None, low_b_bits[::-1],
        lambda path, index: circuit.cx(path, onehot[index]),
    )

    tree = _paper_phase_tree(width, xa, sign, j0, j1)
    tree_nodes, tree_leaves = _tree_stats(tree)
    phase_terms = 0
    phase_calls = 0

    def leaf(path, descriptor):
        nonlocal phase_terms, phase_calls
        (sign_value, unit), a_value, valuation = descriptor
        if valuation == width:
            candidates = [0] if (sign_value, unit) == (0, 0) else []
        elif valuation == width - 1:
            candidates = [0] if sign_value == 0 else []
        else:
            candidates = range(0, 1 << onehot_width, 1 << valuation)
        for index in candidates:
            pair = (a_value, 2 * index)
            phase_calls += 1
            if phase_function(pair, sign_value, unit):
                phase_terms += 1
                circuit.cz(path, onehot[index], condition=circuit.all_lanes)

    _iter_tree(circuit, None, tree, leaf)
    _unary_iterate(
        circuit, None, low_b_bits[::-1],
        lambda path, index: circuit.cx(path, onehot[index]),
    )
    onehot_clean = all(circuit.wires[wire] == 0 for wire in onehot)
    circuit.free(onehot)

    return {
        "onehot_qubits": onehot_count,
        "tree_internal_nodes": tree_nodes,
        "tree_leaves": tree_leaves,
        "phase_function_calls": phase_calls,
        "phase_function_nonzero_terms": phase_terms,
        "toffoli": circuit.toffoli - toffoli_before,
        "x_measurements": circuit.measurements - measurements_before,
        "cnot": circuit.cnot - cnot_before,
        "x_gates": circuit.x_count - x_before,
        "base_live_qubits": base_live,
        "peak_live_qubits": max(peak_before, circuit.peak_live),
        "onehot_register_clean": onehot_clean,
    }


def run_case(width: int, *, force_outcome: int | None = None,
             seed: int = 0) -> dict:
    if width not in FIELD_BY_WIDTH:
        raise ValueError("supported toy widths are 2 and 3")
    modulus = 1 << width
    field_prime, beta = FIELD_BY_WIDTH[width]
    if pow(beta, 3, field_prime) != 1 or beta == 1:
        raise AssertionError("toy beta must be a nontrivial cube root of unity")

    raw_pairs = [
        (a_value, b_value)
        for a_value in range(modulus)
        for b_value in range(modulus)
    ]
    references = [reference_descriptor(pair, width) for pair in raw_pairs]
    canonical_representatives = sorted({
        (reference[0], reference[1]) for reference in references
    })
    representative_index = {
        pair: index for index, pair in enumerate(canonical_representatives)
    }
    inputs = [
        (
            representative_index[(reference[0], reference[1])],
            reference[2],
            reference[3],
        )
        for reference in references
    ]

    circuit = LaneCircuit(len(raw_pairs), seed=seed, force_outcome=force_outcome)
    xa = circuit.load([pair[0] for pair in raw_pairs], width)
    xb = circuit.load([pair[1] for pair in raw_pairs], width)
    input_live = circuit.live

    conversion_forward_start = circuit.toffoli
    sign, j0, j1 = conversion_forward(circuit, xa, xb, width)
    conversion_forward_toffoli = circuit.toffoli - conversion_forward_start
    conversion_map_exact = (
        circuit.read(xa) == [reference[0] for reference in references]
        and circuit.read(xb) == [reference[1] for reference in references]
        and circuit.read([sign]) == [reference[2] for reference in references]
        and circuit.read([j0]) == [int(reference[3] == 1) for reference in references]
        and circuit.read([j1]) == [int(reference[3] == 2) for reference in references]
    )

    xs = list(range(len(canonical_representatives)))
    beta_xs = [(beta * value) % field_prime for value in xs]
    field_width = field_prime.bit_length()
    dx = circuit.load([xs[key] for key, sign_value, unit in inputs], field_width)
    db = circuit.load([beta_xs[key] for key, sign_value, unit in inputs], field_width)

    selection_start = circuit.toffoli
    selection_measurements_start = circuit.measurements
    records = []
    select_mcarry(
        circuit, dx, db, j0, j1, field_prime, field_width,
        xs, beta_xs, records,
    )
    selection_toffoli = circuit.toffoli - selection_start
    selection_measurements = circuit.measurements - selection_measurements_start

    selected = circuit.read(dx)
    residual = circuit.read(db)
    selection_exact = True
    for (key, sign_value, unit), selected_value, residual_value in zip(
        inputs, selected, residual
    ):
        x_value = xs[key]
        beta_value = beta_xs[key]
        third_value = (-x_value - beta_value) % field_prime
        expected = (
            (x_value, third_value) if unit == 0
            else (beta_value, third_value) if unit == 1
            else (third_value, x_value)
        )
        if (selected_value % field_prime, residual_value % field_prime) != expected:
            selection_exact = False
            break

    phase_before = circuit.phase_mask
    phase_before_global = phase_before in (0, circuit.all_lanes)
    expected_correction = _deferred_phase_mask(records, inputs)

    def phase_function(pair, sign_value, unit):
        key = representative_index.get(tuple(pair))
        if key is None:
            return 0
        return _deferred_phase_value(records, key, sign_value, unit)

    oracle = paper_phase_oracle(
        circuit, xa, xb, sign, j0, j1, width, phase_function
    )
    actual_correction = circuit.phase_mask ^ phase_before
    phase_matches_reference = (
        (actual_correction ^ expected_correction) in (0, circuit.all_lanes)
    )
    phase_after_oracle_global = circuit.phase_mask in (0, circuit.all_lanes)
    descriptor_unchanged = (
        circuit.read([sign]) == [reference[2] for reference in references]
        and circuit.read([j0]) == [int(reference[3] == 1) for reference in references]
        and circuit.read([j1]) == [int(reference[3] == 2) for reference in references]
    )
    address_unchanged = (
        circuit.read(xa) == [reference[0] for reference in references]
        and circuit.read(xb) == [reference[1] for reference in references]
    )

    inverse_start = circuit.toffoli
    conversion_inverse(circuit, xa, xb, sign, j0, j1, width)
    conversion_inverse_toffoli = circuit.toffoli - inverse_start
    input_restored = (
        circuit.read(xa) == [pair[0] for pair in raw_pairs]
        and circuit.read(xb) == [pair[1] for pair in raw_pairs]
    )
    phase_after_inverse_global = circuit.phase_mask in (0, circuit.all_lanes)
    expected_live = input_live + 2 * field_width
    all_internal_ancillas_clean = (
        oracle["onehot_register_clean"]
        and circuit.freed_nonzero == 0
        and circuit.live == expected_live
    )

    return {
        "width": width,
        "field_prime": field_prime,
        "beta": beta,
        "raw_residues_checked": len(raw_pairs),
        "canonical_representatives": len(canonical_representatives),
        "conversion_forward_toffoli": conversion_forward_toffoli,
        "select_mcarry_toffoli": selection_toffoli,
        "select_mcarry_x_measurements": selection_measurements,
        "paper_phase_oracle_toffoli": oracle["toffoli"],
        "paper_phase_oracle_x_measurements": oracle["x_measurements"],
        "paper_phase_oracle_cnot": oracle["cnot"],
        "paper_phase_oracle_x_gates": oracle["x_gates"],
        "paper_phase_oracle_onehot_qubits": oracle["onehot_qubits"],
        "paper_phase_oracle_tree_internal_nodes": oracle["tree_internal_nodes"],
        "paper_phase_oracle_tree_leaves": oracle["tree_leaves"],
        "paper_phase_oracle_function_calls": oracle["phase_function_calls"],
        "paper_phase_oracle_nonzero_terms": oracle["phase_function_nonzero_terms"],
        "paper_phase_oracle_peak_live_qubits": oracle["peak_live_qubits"],
        "conversion_inverse_toffoli": conversion_inverse_toffoli,
        "combined_total_toffoli": circuit.toffoli,
        "combined_total_x_measurements": circuit.measurements,
        "combined_peak_live_qubits": circuit.peak_live,
        "phase_before_correction_global": phase_before_global,
        "phase_correction_applied_lanes": expected_correction.bit_count(),
        "phase_oracle_matches_independent_truth_table": phase_matches_reference,
        "phase_after_oracle_global": phase_after_oracle_global,
        "descriptor_unchanged_by_phase_oracle": descriptor_unchanged,
        "canonical_address_unchanged_by_phase_oracle": address_unchanged,
        "conversion_map_matches_reference": conversion_map_exact,
        "selection_matches_classical_unit_rule": selection_exact,
        "inverse_restores_raw_residues": input_restored,
        "phase_after_inverse_global": phase_after_inverse_global,
        "all_internal_ancillas_clean": all_internal_ancillas_clean,
        "branch_measurements": circuit.measurements,
        "branch_seed": seed,
        "forced_outcome": force_outcome,
    }


def build_report() -> dict:
    curves = {}
    for width in (2, 3):
        cases = [
            run_case(width, force_outcome=forced, seed=seed)
            for _, forced, seed in BRANCH_MODES
        ]
        required = (
            "conversion_forward_toffoli",
            "select_mcarry_toffoli",
            "select_mcarry_x_measurements",
            "paper_phase_oracle_toffoli",
            "paper_phase_oracle_x_measurements",
            "paper_phase_oracle_onehot_qubits",
            "paper_phase_oracle_tree_internal_nodes",
            "paper_phase_oracle_tree_leaves",
            "paper_phase_oracle_function_calls",
            "paper_phase_oracle_peak_live_qubits",
            "conversion_inverse_toffoli",
            "combined_total_toffoli",
            "combined_total_x_measurements",
            "combined_peak_live_qubits",
        )
        if any(any(case[key] != cases[0][key] for key in required) for case in cases):
            raise AssertionError("paper phase-oracle resource counts changed by measurement branch")
        checks = (
            "phase_oracle_matches_independent_truth_table",
            "phase_after_oracle_global",
            "descriptor_unchanged_by_phase_oracle",
            "canonical_address_unchanged_by_phase_oracle",
            "conversion_map_matches_reference",
            "selection_matches_classical_unit_rule",
            "inverse_restores_raw_residues",
            "phase_after_inverse_global",
            "all_internal_ancillas_clean",
        )
        if not all(all(case[key] for key in checks) for case in cases):
            raise AssertionError(f"paper phase-oracle integration failed at W={width}")
        if not any(not case["phase_before_correction_global"] for case in cases):
            raise AssertionError("test branches did not exercise a nontrivial deferred phase")
        representative = max(
            cases, key=lambda case: case["paper_phase_oracle_nonzero_terms"]
        )
        curves[str(width)] = {
            "field_prime": representative["field_prime"],
            "beta": representative["beta"],
            "raw_residues_checked": representative["raw_residues_checked"],
            "canonical_representatives": representative["canonical_representatives"],
            "measurement_branches_checked": len(cases),
            "branch_modes": [mode for mode, _, _ in BRANCH_MODES],
            "all_conversion_maps_match_reference": True,
            "all_unit_selection_outputs_exact": True,
            "paper_phase_oracle_matches_independent_truth_table": True,
            "phase_correction_removes_all_relative_phase": True,
            "conversion_inverse_restores_all_raw_residues": True,
            "all_internal_ancillas_clean": True,
            "phase_oracle": {
                "toffoli": representative["paper_phase_oracle_toffoli"],
                "x_measurements": representative["paper_phase_oracle_x_measurements"],
                "onehot_qubits": representative["paper_phase_oracle_onehot_qubits"],
                "tree_internal_nodes": representative["paper_phase_oracle_tree_internal_nodes"],
                "tree_leaves": representative["paper_phase_oracle_tree_leaves"],
                "phase_function_calls": representative["paper_phase_oracle_function_calls"],
                "maximum_nonzero_cz_terms_over_branches": representative["paper_phase_oracle_nonzero_terms"],
                "peak_live_qubits": representative["paper_phase_oracle_peak_live_qubits"],
            },
            "resources": {
                "conversion_forward_toffoli": representative["conversion_forward_toffoli"],
                "select_mcarry_toffoli": representative["select_mcarry_toffoli"],
                "phase_oracle_toffoli": representative["paper_phase_oracle_toffoli"],
                "conversion_inverse_toffoli": representative["conversion_inverse_toffoli"],
                "combined_total_toffoli": representative["combined_total_toffoli"],
                "combined_total_x_measurements": representative["combined_total_x_measurements"],
                "combined_peak_live_qubits": representative["combined_peak_live_qubits"],
            },
        }
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "exact small-width integration of the published canonical-residue "
            "phase-oracle tree, in-place Eisenstein conversion, and measured-carry "
            "unit selection; no physical QPU execution"
        ),
        "paper_reference": {
            "title": "How Small Can a Single Shor Run Be? Limits and Constructions for secp256k1",
            "arxiv": "https://arxiv.org/abs/2611.31585",
            "appendix": "Appendix D, phase_oracle and unit-orbit digits",
            "source_implementation": (
                "https://github.com/a85tract/secp256k1-shor-runs/blob/main/src/o1/hexwin_add.py"
            ),
        },
        "simulator": {
            "model": "bit-sliced phase-aware measurement-branch simulator",
            "measurement_rule": "one common X-basis outcome is shared across all basis lanes per measurement operation",
            "not_a_general_statevector_simulator": True,
        },
        "toy_payload_model": {
            "description": (
                "canonical Eisenstein representatives index a toy finite-field table; "
                "beta is a nontrivial cube root of unity so beta^2*x = -x-beta*x"
            ),
            "not_a_curve_point_table": True,
            "not_a_full_qrom_payload_read_or_point_addition": True,
        },
        "toy_curves": curves,
        "limitations": [
            "Only widths W=2 and W=3 are exhaustively checked.",
            "The table payload is a toy finite-field value, not a secp256k1 point or QROM point-addition accumulator.",
            "Controlled y-negation, sequential QROM payload reads, and the point-addition core are not integrated.",
            "No Shor ECDLP circuit, Grover oracle, Puzzle #71 candidate search, private-key generation, transaction, or QPU job is included.",
        ],
        "next_milestone": (
            "Integrate sequential QROM x/y payload reads, controlled y-negation, "
            "and the point-addition accumulator while preserving one merged deferred "
            "phase oracle and the exact canonical-residue descriptor map."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=Path("reports/toy_eisenstein_paper_phase_oracle.json"),
    )
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "widths": list(report["toy_curves"]),
        "w2_phase_oracle_toffoli": report["toy_curves"]["2"]["phase_oracle"]["toffoli"],
        "w3_phase_oracle_toffoli": report["toy_curves"]["3"]["phase_oracle"]["toffoli"],
        "w2_combined_toffoli": report["toy_curves"]["2"]["resources"]["combined_total_toffoli"],
        "w3_combined_toffoli": report["toy_curves"]["3"]["resources"]["combined_total_toffoli"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
