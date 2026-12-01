"""Exact toy verification of the paper's pair-based six-unit selection.

The script:
* canonicalizes Z[omega]/2**W residues to (x'', sign, unit-power);
* synthesizes a generic reversible permutation for the in-place descriptor map;
* verifies the pair identity beta**2*x = -x - beta*x over toy fields;
* checks the resulting toy curve point against direct scalar multiplication; and
* simulates one X-basis measurement / CZ feed-forward uncomputation primitive.

It is not the paper's optimized 340-Toffoli circuit, a compiled pair arithmetic
network, a full Shor run, or a physical-QPU experiment.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


try:
    from scripts.toy_eisenstein_ring_qrom import (
        CURVES,
        minimum_norm_lift,
        omega_mul_mod,
        point_for_digit,
        unit_action_integer,
        unit_action_mod,
    )
    from scripts.toy_six_unit_orbit_qrom import (
        apply_circuit,
        gate_counts,
        register_value,
        synthesize_permutation,
    )
except ModuleNotFoundError:
    from toy_eisenstein_ring_qrom import (
        CURVES,
        minimum_norm_lift,
        omega_mul_mod,
        point_for_digit,
        unit_action_integer,
        unit_action_mod,
    )
    from toy_six_unit_orbit_qrom import (
        apply_circuit,
        gate_counts,
        register_value,
        synthesize_permutation,
    )


SUPPORTED_WIDTHS = (2, 3)


def _two_adic_valuation(value: int, width: int) -> int:
    if value == 0:
        return width
    return min((value & -value).bit_length() - 1, width)


def _omega_power_mod(
    residue: tuple[int, int], exponent: int, modulus: int
) -> tuple[int, int]:
    result = residue
    for _ in range(exponent % 3):
        result = omega_mul_mod(result, modulus)
    return result


def canonicalize_residue(
    residue: tuple[int, int], width: int
) -> tuple[int, int, int, int]:
    """Return the paper's (x'', sign, j) descriptor for a toy residue.

    The two coordinates are reduced modulo 2**width. For nonzero x, v is the
    common 2-adic valuation. The nonzero pair modulo 2 determines j such that
    omega**(-j) x has first normalized coordinate odd and second even. The
    next bit of that first coordinate selects the sign, making the canonical
    first coordinate 1 mod 4 whenever that bit exists.
    """
    if width not in SUPPORTED_WIDTHS:
        raise ValueError("toy conversion supports widths 2 and 3")
    modulus = 1 << width
    a, b = residue[0] % modulus, residue[1] % modulus
    if a == 0 and b == 0:
        return 0, 0, 0, 0

    valuation = min(
        _two_adic_valuation(a, width),
        _two_adic_valuation(b, width),
    )
    normalized_pair = ((a >> valuation) & 1, (b >> valuation) & 1)
    unit_power = {
        (1, 0): 0,
        (0, 1): 1,
        (1, 1): 2,
    }.get(normalized_pair)
    if unit_power is None:
        raise AssertionError("nonzero residue has an invalid valuation bit pair")

    rotated = _omega_power_mod((a, b), -unit_power, modulus)
    sign_bit = (
        (rotated[0] >> (valuation + 1)) & 1
        if valuation + 1 < width
        else 0
    )
    if sign_bit:
        rotated = (-rotated[0] % modulus, -rotated[1] % modulus)
    return rotated[0], rotated[1], sign_bit, unit_power


def decode_descriptor(
    descriptor: tuple[int, int, int, int], width: int
) -> tuple[int, int]:
    """Invert canonicalize_residue on its valid descriptor image."""
    a, b, sign_bit, unit_power = descriptor
    modulus = 1 << width
    if sign_bit not in (0, 1) or unit_power not in (0, 1, 2):
        raise ValueError("invalid sign or unit-power descriptor")
    return unit_action_mod((a, b), 2 * unit_power + sign_bit, modulus)


def _encode_descriptor(
    descriptor: tuple[int, int, int, int], width: int
) -> int:
    a, b, sign_bit, unit_power = descriptor
    return (
        a
        | (b << width)
        | (sign_bit << (2 * width))
        | (unit_power << (2 * width + 1))
    )


def build_conversion_permutation(width: int) -> tuple[list[int], list[int]]:
    """Extend residue -> descriptor to a permutation on 2W+3 data bits.

    This extension is deliberately generic: states outside the valid input
    subspace are paired only as needed to complete a permutation. It is a
    correctness construction, not the paper's optimized valuation circuit.
    """
    if width not in SUPPORTED_WIDTHS:
        raise ValueError("toy conversion supports widths 2 and 3")
    input_count = 1 << (2 * width)
    data_bits = 2 * width + 3
    state_count = 1 << data_bits
    input_domain = set(range(input_count))

    outputs = []
    for code in range(input_count):
        residue = (code & ((1 << width) - 1), code >> width)
        outputs.append(_encode_descriptor(canonicalize_residue(residue, width), width))
    output_set = set(outputs)
    if len(output_set) != input_count:
        raise AssertionError("canonical descriptor map is not injective")

    permutation: list[int | None] = [None] * state_count
    for source, target in enumerate(outputs):
        permutation[source] = target

    # A target that lies outside the input subspace needs an outgoing edge.
    # Pair those states with unused input states; every other complement state
    # can remain fixed. This makes a full permutation without changing the
    # intended action on clean descriptor inputs.
    complement = set(range(state_count)) - input_domain
    displaced_sources = sorted(complement & output_set)
    unused_input_targets = sorted(input_domain - output_set)
    if len(displaced_sources) != len(unused_input_targets):
        raise AssertionError("permutation completion cardinalities differ")
    for source, target in zip(displaced_sources, unused_input_targets):
        permutation[source] = target

    for state, target in enumerate(permutation):
        if target is None:
            permutation[state] = state

    completed = [int(value) for value in permutation]
    if sorted(completed) != list(range(state_count)):
        raise AssertionError("completed descriptor map is not a permutation")
    return completed, outputs


def build_conversion_circuit(width: int) -> tuple[list[tuple], dict]:
    """Synthesize and exhaustively verify the clean-input descriptor map."""
    permutation, expected_outputs = build_conversion_permutation(width)
    data_bits = 2 * width + 3
    clean_ancilla_count = 2 * width
    ancilla_wires = list(range(data_bits, data_bits + clean_ancilla_count))
    qubit_count = data_bits + clean_ancilla_count

    gates = synthesize_permutation(permutation, data_bits, ancilla_wires)
    forward_counts = gate_counts(gates, qubit_count)
    inverse_counts = gate_counts(list(reversed(gates)), qubit_count)

    data_wires = list(range(data_bits))
    checks = 0
    for input_code, expected in enumerate(expected_outputs):
        initial = input_code
        converted = apply_circuit(initial, gates)
        if register_value(converted, data_wires) != expected:
            raise AssertionError("in-place conversion returned the wrong descriptor")
        if register_value(converted, ancilla_wires) != 0:
            raise AssertionError("conversion left a clean work ancilla dirty")
        restored = apply_circuit(converted, list(reversed(gates)))
        if restored != initial:
            raise AssertionError("inverse conversion did not restore input and ancillas")
        checks += 1

    return gates, {
        "data_qubits": data_bits,
        "descriptor_qubits": 3,
        "clean_work_ancillas": clean_ancilla_count,
        "total_qubits": qubit_count,
        "valid_basis_inputs_checked": checks,
        "all_work_ancillas_clean": True,
        "inverse_restores_input_and_descriptor_ancillas": True,
        "forward": forward_counts,
        "inverse": inverse_counts,
        "both_directions_toffoli": (
            forward_counts["toffoli"] + inverse_counts["toffoli"]
        ),
        "synthesis": (
            "generic full-permutation synthesis using X/CNOT/Toffoli gates; "
            "not an optimized valuation/rotation circuit"
        ),
    }


def pair_unit_select_x(
    x_value: int, beta_x_value: int, unit_power: int, field_prime: int
) -> tuple[int, int]:
    """Apply the paper's two controlled swaps and B <- -(A+B) mod p."""
    if unit_power not in (0, 1, 2):
        raise ValueError("unit power must be 0, 1, or 2")
    a, b = x_value % field_prime, beta_x_value % field_prime
    first_swap = unit_power & 1
    second_swap = (unit_power >> 1) & 1
    if first_swap:
        a, b = b, a
    b = (-a - b) % field_prime
    if second_swap:
        a, b = b, a
    return a, b


def pair_unit_select_x_inverse(
    selected_x: int, residual_x: int, unit_power: int, field_prime: int
) -> tuple[int, int]:
    """Reverse pair_unit_select_x; the modular affine step is an involution."""
    if unit_power not in (0, 1, 2):
        raise ValueError("unit power must be 0, 1, or 2")
    a, b = selected_x % field_prime, residual_x % field_prime
    first_swap = unit_power & 1
    second_swap = (unit_power >> 1) & 1
    if second_swap:
        a, b = b, a
    b = (-a - b) % field_prime
    if first_swap:
        a, b = b, a
    return a, b


def _pair_selection_checks(width: int) -> dict:
    cfg = CURVES[width]
    p = cfg["field_prime"]
    beta = cfg["beta"]
    modulus = 1 << width
    residue_checks = 0
    inverse_checks = 0
    curve_point_checks = 0
    field_identity_checks = 0
    minimum_norm_checks = 0

    # Verify the pair identity for every field element, independently of the
    # particular representative table.
    for x_value in range(p):
        beta_x = beta * x_value % p
        for unit_power in range(3):
            selected, residual = pair_unit_select_x(
                x_value, beta_x, unit_power, p
            )
            expected_x = pow(beta, unit_power, p) * x_value % p
            if selected != expected_x:
                raise AssertionError("pair arithmetic did not select beta**j*x")
            if pair_unit_select_x_inverse(selected, residual, unit_power, p) != (
                x_value,
                beta_x,
            ):
                raise AssertionError("pair arithmetic inverse failed")
            field_identity_checks += 1
            inverse_checks += 1

    for a in range(modulus):
        for b in range(modulus):
            descriptor = canonicalize_residue((a, b), width)
            canonical_a, canonical_b, sign_bit, unit_power = descriptor
            lift = (
                (modulus, 0)
                if (canonical_a, canonical_b) == (0, 0)
                else minimum_norm_lift((canonical_a, canonical_b), width)
            )
            digit = unit_action_integer(lift, 2 * unit_power + sign_bit)
            if (digit[0] % modulus, digit[1] % modulus) != (a, b):
                raise AssertionError("lifted unit digit is not congruent to residue")

            if (canonical_a, canonical_b) != (0, 0):
                if minimum_norm_lift((canonical_a, canonical_b), width) != lift:
                    raise AssertionError("canonical digit is not the minimum-norm lift")
                minimum_norm_checks += 1

            representative_point = point_for_digit(lift, cfg)
            expected_point = point_for_digit(digit, cfg)
            if representative_point is None or expected_point is None:
                raise AssertionError("the selected representative must be finite")
            x_t, y_t = representative_point
            beta_x_t = beta * x_t % p
            selected_x, residual_x = pair_unit_select_x(
                x_t, beta_x_t, unit_power, p
            )
            selected_y = y_t if sign_bit == 0 else (-y_t) % p
            if (selected_x, selected_y) != expected_point:
                raise AssertionError("pair-selected curve point differs from digit point")
            if pair_unit_select_x_inverse(
                selected_x, residual_x, unit_power, p
            ) != (x_t, beta_x_t):
                raise AssertionError("pair-selection inverse did not restore table pair")
            restored_y = (
                selected_y if sign_bit == 0 else (-selected_y) % p
            )
            if restored_y != y_t:
                raise AssertionError("controlled y negation is not self-inverse")

            if decode_descriptor(descriptor, width) != (a, b):
                raise AssertionError("canonical descriptor does not decode")
            residue_checks += 1
            curve_point_checks += 1

    return {
        "residues_checked": residue_checks,
        "field_pair_identity_checks": field_identity_checks,
        "pair_inverse_checks": inverse_checks,
        "curve_point_selection_checks": curve_point_checks,
        "minimum_norm_nonzero_lifts_checked": minimum_norm_checks,
        "all_digits_congruent_to_input_residues": True,
        "all_selected_points_match_direct_toy_scalar_multiplication": True,
        "all_pair_and_y_sign_operations_invertible": True,
        "table_payload_registers": 3,
        "preexpanded_table_payload_registers": 5,
        "table_payload_register_reduction_percent": 40.0,
        "payloads": [
            "x_T",
            "beta*x_T",
            "y_T",
        ],
        "computed_instead_of_stored": [
            "beta**2*x_T = -x_T - beta*x_T (mod p)",
            "-y_T (mod p), controlled by the sign bit",
        ],
        "pair_arithmetic_compiled_to_toffoli": False,
    }


def _apply_hadamard(state: list[complex], wire: int) -> list[complex]:
    result = [0j] * len(state)
    bit = 1 << wire
    scale = 1.0 / (2.0 ** 0.5)
    for base in range(len(state)):
        if base & bit:
            continue
        zero = state[base]
        one = state[base | bit]
        result[base] = (zero + one) * scale
        result[base | bit] = (zero - one) * scale
    return result


def _apply_x_statevector(state: list[complex], wire: int) -> list[complex]:
    result = list(state)
    bit = 1 << wire
    for index in range(len(state)):
        partner = index ^ bit
        if index < partner:
            result[index], result[partner] = state[partner], state[index]
    return result


def _apply_cnot_statevector(
    state: list[complex], control: int, target: int
) -> list[complex]:
    result = list(state)
    for index in range(len(state)):
        if (index >> control) & 1:
            partner = index ^ (1 << target)
            if index < partner:
                result[index], result[partner] = state[partner], state[index]
    return result


def _apply_toffoli_statevector(
    state: list[complex], control_a: int, control_b: int, target: int
) -> list[complex]:
    result = list(state)
    for index in range(len(state)):
        if ((index >> control_a) & 1) and ((index >> control_b) & 1):
            partner = index ^ (1 << target)
            if index < partner:
                result[index], result[partner] = state[partner], state[index]
    return result


def _apply_cz_statevector(
    state: list[complex], control_a: int, control_b: int
) -> list[complex]:
    result = list(state)
    for index in range(len(state)):
        if ((index >> control_a) & 1) and ((index >> control_b) & 1):
            result[index] = -result[index]
    return result


def _measure_z_branch(
    state: list[complex], wire: int, outcome: int
) -> tuple[list[complex], float]:
    projected = [
        amplitude if ((index >> wire) & 1) == outcome else 0j
        for index, amplitude in enumerate(state)
    ]
    probability = sum(abs(amplitude) ** 2 for amplitude in projected)
    if probability <= 0:
        raise AssertionError("measurement branch has zero probability")
    scale = probability ** -0.5
    return [amplitude * scale for amplitude in projected], probability


def _remove_measured_qubit(
    state: list[complex], wire: int, outcome: int, remaining_qubits: int
) -> list[complex]:
    reduced = [0j] * (1 << remaining_qubits)
    low_mask = (1 << wire) - 1
    for new_index in range(1 << remaining_qubits):
        low = new_index & low_mask
        high = new_index >> wire
        old_index = low | (outcome << wire) | (high << (wire + 1))
        reduced[new_index] = state[old_index]
    return reduced


def _state_fidelity(
    ideal: list[complex], actual: list[complex]
) -> float:
    overlap = sum(a.conjugate() * b for a, b in zip(ideal, actual))
    return float(abs(overlap) ** 2)


def simulate_x_basis_uncompute() -> dict:
    """Exact statevector check of X-measurement plus outcome-conditioned CZ.

    A Toffoli computes x0 AND x1 into a scratch qubit. H followed by Z
    measurement is an X-basis measurement of that scratch. The outcome m
    contributes (-1)**(m*x0*x1); a CZ on the two data qubits for m=1 removes
    that phase and restores the coherent |++> state.
    """
    initial = [0j] * 8
    initial[0] = 1.0
    initial = _apply_hadamard(initial, 0)
    initial = _apply_hadamard(initial, 1)
    initial = _apply_toffoli_statevector(initial, 0, 1, 2)
    initial = _apply_hadamard(initial, 2)

    ideal_data = [0.5 + 0j] * 4
    branches = []
    for outcome in (0, 1):
        projected, probability = _measure_z_branch(initial, 2, outcome)
        data_state = _remove_measured_qubit(projected, 2, outcome, 2)
        uncorrected_fidelity = _state_fidelity(ideal_data, data_state)

        corrected = data_state
        if outcome == 1:
            corrected = _apply_cz_statevector(corrected, 0, 1)
        corrected_fidelity = _state_fidelity(ideal_data, corrected)
        branches.append({
            "measurement_outcome": outcome,
            "probability": probability,
            "uncorrected_data_fidelity": uncorrected_fidelity,
            "data_fidelity_after_feed_forward_cz": corrected_fidelity,
        })

    if any(abs(row["probability"] - 0.5) > 1e-12 for row in branches):
        raise AssertionError("X-basis measurement outcomes are not uniform")
    if any(abs(row["data_fidelity_after_feed_forward_cz"] - 1.0) > 1e-12
           for row in branches):
        raise AssertionError("feed-forward CZ did not restore the data state")
    if abs(branches[1]["uncorrected_data_fidelity"] - 0.25) > 1e-12:
        raise AssertionError("negative control did not expose the missing CZ phase")

    return {
        "primitive": (
            "Toffoli compute-AND into scratch; H plus Z-measure scratch; "
            "apply outcome-conditioned CZ to the data register"
        ),
        "simulator": "exact three-qubit statevector (pure Python)",
        "measurement_basis": "X",
        "outcomes_uniform": True,
        "branches": branches,
        "corrected_state_fidelity_for_every_branch": 1.0,
        "negative_control_m1_fidelity_without_cz": 0.25,
        "demonstrates_generic_measurement_assisted_uncomputation": True,
        "reproduces_paper_unit_orbit_carry_network": False,
    }


def simulate_split_address_qrom_uncompute() -> dict:
    """Exact small QROM example of split-address measurement-based cleanup.

    The two-bit address selects one classical payload bit. After loading the
    payload, it is measured in X. The measurement-conditioned phase is removed
    by decoding the low/high address halves to one-hot flags, applying CZ for
    each table row whose payload bit is one, then uncomputing both decoders.
    """
    table = (1, 0, 1, 1)
    initial = [0j] * 8
    initial[0] = 1.0
    initial = _apply_hadamard(initial, 0)
    initial = _apply_hadamard(initial, 1)

    # Reversible two-control QROM load: payload ^= table[address].
    loaded = initial
    for row, payload_bit in enumerate(table):
        if not payload_bit:
            continue
        controls = (0, 1)  # low address bit, high address bit
        zero_controls = [
            wire for wire, value in zip(controls, (row & 1, (row >> 1) & 1))
            if value == 0
        ]
        for wire in zero_controls:
            loaded = _apply_x_statevector(loaded, wire)
        loaded = _apply_toffoli_statevector(loaded, 0, 1, 2)
        for wire in reversed(zero_controls):
            loaded = _apply_x_statevector(loaded, wire)

    measured = _apply_hadamard(loaded, 2)
    ideal_address = [0.5 + 0j] * 4
    branches = []
    for outcome in (0, 1):
        projected, probability = _measure_z_branch(measured, 2, outcome)
        address_state = _remove_measured_qubit(projected, 2, outcome, 2)
        uncorrected_fidelity = _state_fidelity(ideal_address, address_state)

        # Reinsert four clean decoder flags: low root/child, high root/child.
        work = [0j] * 64
        for address, amplitude in enumerate(address_state):
            work[address] = amplitude

        # Decode low and high one-bit address halves to [not-bit, bit].
        work = _apply_x_statevector(work, 2)
        work = _apply_toffoli_statevector(work, 2, 0, 3)
        work = _apply_cnot_statevector(work, 3, 2)
        work = _apply_x_statevector(work, 4)
        work = _apply_toffoli_statevector(work, 4, 1, 5)
        work = _apply_cnot_statevector(work, 5, 4)

        cz_count = 0
        if outcome == 1:
            for row, payload_bit in enumerate(table):
                if not payload_bit:
                    continue
                high_value, low_value = row >> 1, row & 1
                high_flag = 4 + high_value
                low_flag = 2 + low_value
                work = _apply_cz_statevector(work, high_flag, low_flag)
                cz_count += 1

        # Clear high decoder, then low decoder, exactly reversing each map.
        work = _apply_cnot_statevector(work, 5, 4)
        work = _apply_toffoli_statevector(work, 4, 1, 5)
        work = _apply_x_statevector(work, 4)
        work = _apply_cnot_statevector(work, 3, 2)
        work = _apply_toffoli_statevector(work, 2, 0, 3)
        work = _apply_x_statevector(work, 2)

        clean_flag_probability = sum(
            abs(amplitude) ** 2
            for index, amplitude in enumerate(work)
            if (index >> 2) != 0
        )
        final_address = work[:4]
        corrected_fidelity = _state_fidelity(ideal_address, final_address)
        branches.append({
            "measurement_outcome": outcome,
            "probability": probability,
            "uncorrected_data_fidelity": uncorrected_fidelity,
            "data_fidelity_after_split_address_fixup": corrected_fidelity,
            "clean_decoder_flag_probability": 1.0 - clean_flag_probability,
            "cz_fixup_count": cz_count,
        })

    expected_fixup_toffolis = (
        2 * ((1 << 1) + (1 << 1)) - 4
    )
    if expected_fixup_toffolis != 4:
        raise AssertionError("unexpected width-2 split decoder cost")
    if any(abs(row["probability"] - 0.5) > 1e-12 for row in branches):
        raise AssertionError("split-QROM measurement outcomes are not uniform")
    if any(abs(row["data_fidelity_after_split_address_fixup"] - 1.0) > 1e-12
           for row in branches):
        raise AssertionError("split-address fixup did not restore the address state")
    if any(abs(row["clean_decoder_flag_probability"] - 1.0) > 1e-12
           for row in branches):
        raise AssertionError("split-address decoder flags were not cleaned")
    if abs(branches[1]["uncorrected_data_fidelity"] - 0.25) > 1e-12:
        raise AssertionError("negative control did not expose the table phase")
    if branches[1]["cz_fixup_count"] != sum(table):
        raise AssertionError("split-address CZ count does not match table payload")

    return {
        "primitive": (
            "two-bit-address, one-bit QROM; X-measure payload; split address "
            "into one-hot low/high decoders; measurement-conditioned CZ "
            "per table-one row; uncompute decoders"
        ),
        "simulator": "exact six-qubit post-measurement statevector (pure Python)",
        "measurement_basis": "X",
        "table_payload_bits": 1,
        "table": list(table),
        "address_bits": 2,
        "address_split": [1, 1],
        "one_hot_decoder_flags": 4,
        "decoder_toffolis_per_branch": expected_fixup_toffolis,
        "cz_fixups_when_measurement_is_one": sum(table),
        "fixup_cost_formula": "2*(2**floor(w/2)+2**ceil(w/2))-4",
        "outcomes_uniform": True,
        "branches": branches,
        "corrected_state_fidelity_for_every_branch": 1.0,
        "negative_control_m1_fidelity_without_fixup": 0.25,
        "demonstrates_split_address_qrom_measurement_cleanup": True,
        "scales_to_full_256_bit_payload_or_16_bit_address": False,
    }

def build_report(widths: tuple[int, ...] = SUPPORTED_WIDTHS) -> dict:
    if not widths or any(width not in SUPPORTED_WIDTHS for width in widths):
        raise ValueError("report widths must be selected from (2, 3)")
    width_reports = {}
    for width in widths:
        gates, conversion = build_conversion_circuit(width)
        pair_selection = _pair_selection_checks(width)
        counts = Counter(gate[0] for gate in gates)
        width_reports[str(width)] = {
            "modulus": 1 << width,
            "residue_count": (1 << width) ** 2,
            "canonical_representatives": len({
                canonicalize_residue((a, b), width)[:2]
                for a in range(1 << width)
                for b in range(1 << width)
            }),
            "conversion": conversion,
            "pair_selection": pair_selection,
            "compiled_conversion_gate_counts": dict(sorted(counts.items())),
        }

    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "exact toy canonical-descriptor permutation and pair-based "
            "six-unit arithmetic verification; one generic X-basis/CZ "
            "uncomputation primitive simulated; no physical QPU execution"
        ),
        "paper_reference": {
            "title": "How Small Can a Single Shor Run Be? Limits and Constructions for secp256k1",
            "arxiv": "2611.31585v1",
            "url": "https://arxiv.org/abs/2611.31585",
            "relevant_sections": [
                "Section V.B.1.c: pair-based unit selection",
                "Appendix D.a: in-place residue-to-(x'', sign, j) conversion",
                "Appendix C: X-basis measurement and deferred phase correction",
            ],
            "published_conversion_claim": (
                "The paper reports 340 Toffoli gates for conversion in both "
                "directions and three descriptor qubits per window."
            ),
        },
        "widths": width_reports,
        "measurement_assisted_uncompute": simulate_x_basis_uncompute(),
        "split_address_qrom_uncompute": simulate_split_address_qrom_uncompute(),
        "limits": [
            "The in-place descriptor circuit is generic permutation synthesis, not the paper's optimized valuation circuit.",
            "The generic converter uses 2W clean work ancillas in addition to the 3 descriptor qubits.",
            "Pair selection is functionally verified over toy fields but its modular arithmetic has not been decomposed into a Toffoli circuit.",
            "The X-basis/CZ simulation is a standalone AND-uncompute primitive, not the paper's full carry-measurement and deferred phase-oracle layer.",
            "Toy curves at W=2 and W=3 do not establish secp256k1 resource counts or cryptanalytic capability.",
            "No candidate private-key search, candidate-scalar enumeration, or Bitcoin transaction operation is performed.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--width",
        choices=("all", "2", "3"),
        default="all",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/toy_eisenstein_pair_unit_conversion.json"),
    )
    args = parser.parse_args()
    widths = SUPPORTED_WIDTHS if args.width == "all" else (int(args.width),)
    report = build_report(widths)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "widths": {
            width: {
                "residues": item["residue_count"],
                "converter_toffoli_forward": item["conversion"]["forward"]["toffoli"],
                "converter_toffoli_both_directions": item["conversion"]["both_directions_toffoli"],
                "converter_qubits": item["conversion"]["total_qubits"],
                "pair_point_checks": item["pair_selection"]["curve_point_selection_checks"],
            }
            for width, item in report["widths"].items()
        },
        "measurement_uncompute": report["measurement_assisted_uncompute"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
