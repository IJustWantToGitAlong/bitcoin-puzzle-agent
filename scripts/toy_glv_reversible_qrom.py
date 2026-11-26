"""Reversible toy QROM for a GLV scalar-decomposition table.

The circuit computes |k>|y>|0...0> -> |k>|y XOR enc(k1,k2)>|0...0>
for a 61-element toy j=0 subgroup. It is a deliberately simple Toffoli-chain
QROM baseline, not an arithmetic GLV circuit or a secp256k1 key search.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts.toy_glv_decomposition import decompose_toy_scalar, find_glv_toy_curve
except ModuleNotFoundError:  # Support direct execution as `python scripts/...py`.
    from toy_glv_decomposition import decompose_toy_scalar, find_glv_toy_curve

Q = 61
FIELD_P = 61
CURVE_B = 2
LAMBDA = 13
OFFSET = 4
INPUT_BITS = 6
COMPONENT_BITS = 4
OUTPUT_BITS = 2 * COMPONENT_BITS
ANCILLA_BITS = 4
INPUT_START = 0
OUTPUT_K1_START = INPUT_BITS
OUTPUT_K2_START = INPUT_BITS + COMPONENT_BITS
ANCILLA_START = INPUT_BITS + OUTPUT_BITS
TOTAL_QUBITS = INPUT_BITS + OUTPUT_BITS + ANCILLA_BITS


def _x(target: int) -> tuple:
    return ("x", target)


def _toffoli(control_a: int, control_b: int, target: int) -> tuple:
    return ("toffoli", control_a, control_b, target)


def signed_component_code(value: int) -> int:
    code = value + OFFSET
    if not 0 <= code < (1 << COMPONENT_BITS):
        raise ValueError("toy GLV component does not fit the signed offset encoding")
    return code


def qrom_row_order() -> list[int]:
    """Find a deterministic Hamiltonian path through the valid input addresses.

    The Warnsdorff-style rule visits an unused Hamming-1 neighbor with the fewest
    remaining unused neighbors. For this fixed 61-of-64 domain it finds a path
    covering every valid row, so only one input-control X is needed between rows.
    """
    unused = set(range(Q))

    def unused_degree(value: int) -> int:
        return sum((value ^ (1 << bit)) in unused for bit in range(INPUT_BITS))

    start = min(unused, key=lambda value: (unused_degree(value), value))
    order = [start]
    unused.remove(start)
    while unused:
        current = order[-1]
        candidates = [
            current ^ (1 << bit)
            for bit in range(INPUT_BITS)
            if (current ^ (1 << bit)) in unused
        ]
        if not candidates:
            raise AssertionError("no Hamming-1 Hamiltonian continuation for toy QROM domain")
        nxt = min(candidates, key=lambda value: (unused_degree(value), value))
        order.append(nxt)
        unused.remove(nxt)
    return order


def binary_order_x_count() -> int:
    """X-gate count for independently preparing/restoring each binary row."""
    input_mask = (1 << INPUT_BITS) - 1
    return 2 * sum(((~k) & input_mask).bit_count() for k in range(Q))


def build_qrom_gates() -> list[tuple]:
    """Build a reversible truth-table lookup with clean reusable ancillas."""
    curve = find_glv_toy_curve(FIELD_P, CURVE_B)
    if curve["q"] != Q or curve["lambda"] != LAMBDA:
        raise AssertionError("toy curve/eigenvalue constants changed")
    controls = list(range(INPUT_START, INPUT_START + INPUT_BITS))
    a0, a1, a2, a3 = range(ANCILLA_START, ANCILLA_START + ANCILLA_BITS)
    gates = []
    input_mask = (1 << INPUT_BITS) - 1
    current_negative_mask = 0

    for k in qrom_row_order():
        k1, k2 = decompose_toy_scalar(k, Q, LAMBDA)
        code1 = signed_component_code(k1)
        code2 = signed_component_code(k2)

        # Convert the current row's zero bits into positive controls. Keep this
        # mask between rows and update only the bits that change (one bit here).
        desired_negative_mask = (~k) & input_mask
        transition_mask = current_negative_mask ^ desired_negative_mask
        gates.extend(_x(bit) for bit in range(INPUT_BITS) if (transition_mask >> bit) & 1)

        # Compute the six-way equality predicate into four clean ancillas.
        gates.extend([
            _toffoli(controls[0], controls[1], a0),
            _toffoli(a0, controls[2], a1),
            _toffoli(a1, controls[3], a2),
            _toffoli(a2, controls[4], a3),
        ])

        # XOR the signed component codes into the output register.
        for bit in range(COMPONENT_BITS):
            if (code1 >> bit) & 1:
                gates.append(_toffoli(a3, controls[5], OUTPUT_K1_START + bit))
            if (code2 >> bit) & 1:
                gates.append(_toffoli(a3, controls[5], OUTPUT_K2_START + bit))

        # Uncompute the predicate so all four ancillas return to zero.
        gates.extend([
            _toffoli(a2, controls[4], a3),
            _toffoli(a1, controls[3], a2),
            _toffoli(a0, controls[2], a1),
            _toffoli(controls[0], controls[1], a0),
        ])
        current_negative_mask = desired_negative_mask

    # Restore the original input register after the final table row.
    gates.extend(_x(bit) for bit in range(INPUT_BITS) if (current_negative_mask >> bit) & 1)
    return gates


def apply_gate(state: int, gate: tuple) -> int:
    if gate[0] == "x":
        return state ^ (1 << gate[1])
    if gate[0] == "toffoli":
        _, a, b, target = gate
        if ((state >> a) & 1) and ((state >> b) & 1):
            return state ^ (1 << target)
        return state
    raise ValueError(f"unsupported reversible gate: {gate[0]}")


def apply_circuit(state: int, gates: list[tuple]) -> int:
    for gate in gates:
        state = apply_gate(state, gate)
    return state


def apply_inverse(state: int, gates: list[tuple]) -> int:
    # X and Toffoli are self-inverse; reverse gate order.
    for gate in reversed(gates):
        state = apply_gate(state, gate)
    return state


def input_state(k: int, output_word: int = 0) -> int:
    if not 0 <= k < (1 << INPUT_BITS):
        raise ValueError("input does not fit the six-bit toy register")
    if not 0 <= output_word < (1 << OUTPUT_BITS):
        raise ValueError("output word does not fit the eight-bit register")
    return k | (output_word << OUTPUT_K1_START)


def expected_output_word(k: int) -> int:
    if not 0 <= k < Q:
        return 0
    k1, k2 = decompose_toy_scalar(k, Q, LAMBDA)
    return signed_component_code(k1) | (signed_component_code(k2) << COMPONENT_BITS)


def verify_circuit(gates: list[tuple]) -> dict:
    ancilla_mask = ((1 << ANCILLA_BITS) - 1) << ANCILLA_START
    checked = 0
    valid = 0
    invalid = 0
    xor_checked = 0
    for k in range(1 << INPUT_BITS):
        initial = input_state(k)
        actual = apply_circuit(initial, gates)
        expected = input_state(k, expected_output_word(k))
        if actual != expected:
            raise AssertionError(f"QROM output mismatch for toy input {k}")
        if actual & ancilla_mask:
            raise AssertionError(f"ancillas not clean for toy input {k}")
        if apply_inverse(actual, gates) != initial:
            raise AssertionError(f"inverse circuit failed for toy input {k}")
        checked += 1
        if k < Q:
            valid += 1
        else:
            invalid += 1

        # Test the promised XOR behavior for a nonzero output register.
        prior = ((k * 73) ^ 0xA5) & ((1 << OUTPUT_BITS) - 1)
        initial_y = input_state(k, prior)
        expected_y = prior ^ expected_output_word(k)
        if apply_circuit(initial_y, gates) != input_state(k, expected_y):
            raise AssertionError(f"QROM XOR target behavior failed for toy input {k}")
        xor_checked += 1

    # Sparse two-branch statevector check: a reversible gate network must
    # preserve both amplitudes and return to the same branches after uncompute.
    amp = 2 ** -0.5
    superposition = {
        input_state(5): complex(amp, 0.0),
        input_state(17): complex(amp, 0.0),
    }
    transformed = {}
    for basis, amplitude in superposition.items():
        out = apply_circuit(basis, gates)
        transformed[out] = transformed.get(out, 0j) + amplitude
    restored = {}
    for basis, amplitude in transformed.items():
        out = apply_inverse(basis, gates)
        restored[out] = restored.get(out, 0j) + amplitude
    if len(transformed) != 2 or restored != superposition:
        raise AssertionError("sparse coherent superposition/uncompute check failed")

    order = qrom_row_order()
    if sorted(order) != list(range(Q)):
        raise AssertionError("QROM row order does not cover every valid address exactly once")
    if any((left ^ right).bit_count() != 1 for left, right in zip(order, order[1:])):
        raise AssertionError("QROM row order is not Hamming-1 adjacent")

    return {
        "basis_inputs_checked": checked,
        "valid_toy_group_elements": valid,
        "invalid_six_bit_inputs_left_unchanged": invalid,
        "xor_target_cases_checked": xor_checked,
        "all_ancillas_clean": True,
        "inverse_restores_all_basis_cases": True,
        "two_branch_superposition_preserved": True,
        "row_order_covers_valid_domain": True,
        "adjacent_rows_differ_by_one_bit": True,
    }


def build_report() -> dict:
    curve = find_glv_toy_curve(FIELD_P, CURVE_B)
    gates = build_qrom_gates()
    toffoli_count = sum(gate[0] == "toffoli" for gate in gates)
    x_count = sum(gate[0] == "x" for gate in gates)
    binary_x_baseline = binary_order_x_count()
    row_order = qrom_row_order()
    table_rows = []
    output_toffolis = 0
    for k in range(Q):
        k1, k2 = decompose_toy_scalar(k, Q, LAMBDA)
        code1 = signed_component_code(k1)
        code2 = signed_component_code(k2)
        output_toffolis += code1.bit_count() + code2.bit_count()
        table_rows.append({
            "toy_group_element": k,
            "k1": k1,
            "k2": k2,
            "encoded_k1": code1,
            "encoded_k2": code2,
        })
    base_toffolis = 8 * Q
    if toffoli_count != base_toffolis + output_toffolis:
        raise AssertionError("Toffoli accounting does not match generated gate list")
    if curve["beta"] != 47 or curve["P"] != (1, 8):
        raise AssertionError("toy curve generator/endomorphism constants changed")
    if x_count != 64 or binary_x_baseline != 380:
        raise AssertionError("toy QROM row-transition X accounting changed")
    checks = verify_circuit(gates)
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "reversible toy QROM lookup for a tiny GLV decomposition table; "
            "not a secp256k1 circuit, not a complete point multiplication, and not a QPU execution"
        ),
        "toy_curve": {
            "field_prime": FIELD_P,
            "curve_b": CURVE_B,
            "group_order": Q,
            "beta": 47,
            "lambda": LAMBDA,
            "generator": [1, 8],
            "endomorphism": "phi(x,y)=(beta*x,y)",
        },
        "registers": {
            "input_k_bits": INPUT_BITS,
            "output_k1_bits": COMPONENT_BITS,
            "output_k2_bits": COMPONENT_BITS,
            "clean_ancilla_bits": ANCILLA_BITS,
            "total_logical_qubits": TOTAL_QUBITS,
            "signed_component_offset": OFFSET,
        },
        "gate_counts": {
            "toffoli_total": toffoli_count,
            "toffoli_predicate_compute_uncompute": base_toffolis,
            "toffoli_output_xor": output_toffolis,
            "naive_exact_t_count_7t_per_toffoli": 7 * toffoli_count,
            "t_count_estimate_method": "naive exact 7-T Toffoli decomposition; no relative-phase or circuit-wide optimization",
            "x_total": x_count,
            "binary_order_x_baseline": binary_x_baseline,
            "x_gate_reduction_percent_vs_binary_order": 100 * (binary_x_baseline - x_count) / binary_x_baseline,
            "total_elementary_gates": len(gates),
            "binary_order_total_elementary_gate_baseline": toffoli_count + binary_x_baseline,
            "total_gate_reduction_percent_vs_binary_order": 100 * (binary_x_baseline - x_count) / (toffoli_count + binary_x_baseline),
            "sequential_gate_list_length": len(gates),
            "depth": None,
        },
        "method": {
            "operation": "|k>|y>|0^4> -> |k>|y XOR encode(k1,k2)>|0^4>",
            "lookup": "one equality predicate per valid six-bit toy input, computed/uncomputed with four Toffoli ancillas",
            "row_order_strategy": "deterministic Warnsdorff-style Hamming-1 Hamiltonian path through all 61 valid addresses",
            "input_control_updates": "carry the negative-control mask between rows and restore it once at the end",
            "input_register_preserved": True,
            "ancillas_uncomputed": True,
            "decomposition_method": "small toy table generated by bounded search; not a reversible lattice arithmetic circuit",
            "point_addition_included": False,
            "qrom_optimized": False,
            "t_count_is_compiled_or_measured": False,
        },
        "verification": checks,
        "row_order": row_order,
        "table": table_rows,
        "limitations": [
            "This is a reversible lookup of a 61-entry toy table, not a scalable arithmetic decomposition.",
            "The decomposition arithmetic is replaced by a truth table; this is a deliberately simple QROM baseline.",
            "No elliptic-curve point addition or scalar multiplication circuit is included.",
            "The 670 Toffoli count is not a secp256k1 estimate and cannot be extrapolated to 256 bits.",
            "The circuit is not optimized for T-count, depth, connectivity, or fault tolerance; the X-gate row-order reduction is only a toy-domain control-update optimization.",
            "The 7-T-per-Toffoli figure is a naive decomposition estimate, not a compiled T count; relative-phase Toffoli and circuit-wide optimizations are not modeled.",
            "No secp256k1 scalar values were enumerated or decomposed.",
            "No private-key material was generated or stored, and no QPU job was submitted.",
        ],
        "safety": {
            "secp256k1_scalar_enumeration_performed": False,
            "private_key_material_generated_or_stored": False,
            "transactions_constructed_or_signed": False,
            "physical_qpu_jobs_submitted": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/toy_glv_reversible_qrom.json"))
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["verification"]["basis_inputs_checked"] == (1 << INPUT_BITS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
