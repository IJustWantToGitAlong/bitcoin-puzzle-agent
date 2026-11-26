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

from scripts.toy_glv_decomposition import decompose_toy_scalar, find_glv_toy_curve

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


def build_qrom_gates() -> list[tuple]:
    """Build a reversible truth-table lookup with clean reusable ancillas."""
    curve = find_glv_toy_curve(FIELD_P, CURVE_B)
    if curve["q"] != Q or curve["lambda"] != LAMBDA:
        raise AssertionError("toy curve/eigenvalue constants changed")
    controls = list(range(INPUT_START, INPUT_START + INPUT_BITS))
    a0, a1, a2, a3 = range(ANCILLA_START, ANCILLA_START + ANCILLA_BITS)
    gates = []

    for k in range(Q):
        k1, k2 = decompose_toy_scalar(k, Q, LAMBDA)
        code1 = signed_component_code(k1)
        code2 = signed_component_code(k2)

        # Turn zero-valued input bits into positive controls for this row.
        negative_controls = [bit for bit in range(INPUT_BITS) if ((k >> bit) & 1) == 0]
        gates.extend(_x(bit) for bit in negative_controls)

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
        gates.extend(_x(bit) for bit in reversed(negative_controls))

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

    return {
        "basis_inputs_checked": checked,
        "valid_toy_group_elements": valid,
        "invalid_six_bit_inputs_left_unchanged": invalid,
        "xor_target_cases_checked": xor_checked,
        "all_ancillas_clean": True,
        "inverse_restores_all_basis_cases": True,
        "two_branch_superposition_preserved": True,
    }


def build_report() -> dict:
    gates = build_qrom_gates()
    toffoli_count = sum(gate[0] == "toffoli" for gate in gates)
    x_count = sum(gate[0] == "x" for gate in gates)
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
            "x_total": x_count,
            "sequential_gate_list_length": len(gates),
            "depth": None,
        },
        "method": {
            "operation": "|k>|y>|0^4> -> |k>|y XOR encode(k1,k2)>|0^4>",
            "lookup": "one equality predicate per valid six-bit toy input, computed/uncomputed with four Toffoli ancillas",
            "input_register_preserved": True,
            "ancillas_uncomputed": True,
            "decomposition_method": "small toy table generated by bounded search; not a reversible lattice arithmetic circuit",
            "point_addition_included": False,
            "qrom_optimized": False,
        },
        "verification": checks,
        "table": table_rows,
        "limitations": [
            "This is a reversible lookup of a 61-entry toy table, not a scalable arithmetic decomposition.",
            "The decomposition arithmetic is replaced by a truth table; this is a deliberately simple QROM baseline.",
            "No elliptic-curve point addition or scalar multiplication circuit is included.",
            "The 670 Toffoli count is not a secp256k1 estimate and cannot be extrapolated to 256 bits.",
            "The circuit is not optimized for T-count, depth, connectivity, or fault tolerance.",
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
