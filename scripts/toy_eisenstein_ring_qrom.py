"""Faithful toy Eisenstein-ring unit-orbit QROM on small j=0 curves.

The window input is a residue a+b*omega in Z[omega]/2**W. Each orbit is
represented once; its minimum-norm nonzero lift supplies the representative
curve point, and the unit descriptor applies +/-phi**j. The zero class uses
the nonzero lift 2**W to avoid loading the identity.

This is an exact toy reversible-circuit study, not the paper's optimized
340-Toffoli digit-conversion circuit, not a full Shor run, and not a
secp256k1 scalar search.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts.toy_six_unit_orbit_qrom import (
        append_anf,
        append_mcx,
        apply_circuit,
        gate_counts,
        register_value,
        synthesize_permutation,
        x_gate,
    )
except ModuleNotFoundError:
    from toy_six_unit_orbit_qrom import (
        append_anf,
        append_mcx,
        apply_circuit,
        gate_counts,
        register_value,
        synthesize_permutation,
        x_gate,
    )


CURVES = {
    2: {
        "field_prime": 13,
        "curve_b": 2,
        "group_order": 19,
        "beta": 3,
        "lambda": 11,
        "generator": (1, 4),
        "coordinate_bits": 4,
    },
    3: {
        "field_prime": 67,
        "curve_b": 2,
        "group_order": 73,
        "beta": 37,
        "lambda": 8,
        "generator": (2, 12),
        "coordinate_bits": 7,
    },
}


def point_add(P, Q, p: int, b: int):
    """Affine addition on y^2=x^3+b over F_p; None is infinity."""
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if P == Q:
        if y1 % p == 0:
            return None
        slope = 3 * x1 * x1 * pow(2 * y1, -1, p) % p
    else:
        slope = (y2 - y1) * pow((x2 - x1) % p, -1, p) % p
    x3 = (slope * slope - x1 - x2) % p
    return x3, (slope * (x1 - x3) - y1) % p


def point_mul(k: int, P, p: int, b: int, order: int):
    """Double-and-add for a public toy-curve scalar."""
    k %= order
    result = None
    addend = P
    while k:
        if k & 1:
            result = point_add(result, addend, p, b)
        addend = point_add(addend, addend, p, b)
        k >>= 1
    return result


def curve_points(p: int, b: int) -> list:
    """Enumerate a tiny public toy curve, including infinity."""
    return [None] + [
        (x, y)
        for x in range(p)
        for y in range(p)
        if (y * y - x**3 - b) % p == 0
    ]


def verify_curve_automorphisms(width: int) -> dict:
    """Exhaustively verify the six unit maps on the toy prime-order group."""
    cfg = CURVES[width]
    p, b, q = cfg["field_prime"], cfg["curve_b"], cfg["group_order"]
    beta, lam, G = cfg["beta"], cfg["lambda"], cfg["generator"]
    points = curve_points(p, b)
    if len(points) != q:
        raise AssertionError("toy curve point count differs from configured prime order")
    if pow(beta, 3, p) != 1 or beta == 1:
        raise AssertionError("beta is not a nontrivial cube root of unity")
    if (lam * lam + lam + 1) % q:
        raise AssertionError("lambda is not a root of x^2+x+1 modulo the group order")
    if point_mul(q, G, p, b, q) is not None or point_mul(1, G, p, b, q) != G:
        raise AssertionError("configured generator does not have the claimed order")
    multiples = [point_mul(k, G, p, b, q) for k in range(q)]
    if len(set(multiples)) != q or set(multiples) != set(points):
        raise AssertionError("generator multiples do not cover the toy curve group")

    checks = 0
    for j in range(3):
        for sign_bit in range(2):
            for k, P in enumerate(multiples):
                if P is None:
                    actual = None
                else:
                    x, y = P
                    actual = (pow(beta, j, p) * x % p,
                              y if sign_bit == 0 else (-y) % p)
                signed = k if sign_bit == 0 else -k
                expected = point_mul((signed * pow(lam, j, q)) % q,
                                     G, p, b, q)
                if actual != expected:
                    raise AssertionError("curve unit does not match its scalar eigenvalue")
                checks += 1
    return {
        "field_prime": p,
        "curve_b": b,
        "group_order": q,
        "beta": beta,
        "lambda": lam,
        "generator": list(G),
        "curve_points_including_infinity": len(points),
        "six_unit_scalar_identities_checked": checks,
        "all_six_units_match_group_action": True,
    }


def omega_mul_mod(z: tuple[int, int], modulus: int) -> tuple[int, int]:
    """Multiply a+b*omega by omega modulo modulus, omega^2+omega+1=0."""
    a, b = z
    return (-b % modulus, (a - b) % modulus)


def unit_action_mod(z: tuple[int, int], unit_index: int,
                    modulus: int) -> tuple[int, int]:
    """Apply unit 2*j+sign_bit, in order +1,-1,+omega,-omega,+omega^2,-omega^2."""
    a, b = z
    for _ in range(unit_index // 2):
        a, b = omega_mul_mod((a, b), modulus)
    if unit_index % 2:
        a, b = (-a % modulus), (-b % modulus)
    return a, b


def omega_mul_integer(z: tuple[int, int]) -> tuple[int, int]:
    a, b = z
    return -b, a - b


def unit_action_integer(z: tuple[int, int], unit_index: int) -> tuple[int, int]:
    """Apply the same six units to an unreduced Eisenstein integer."""
    a, b = z
    for _ in range(unit_index // 2):
        a, b = omega_mul_integer((a, b))
    if unit_index % 2:
        a, b = -a, -b
    return a, b


def eisenstein_norm(z: tuple[int, int]) -> int:
    a, b = z
    return a * a - a * b + b * b


def centered(value: int, modulus: int) -> int:
    return ((value + modulus // 2) % modulus) - modulus // 2


def minimum_norm_lift(residue: tuple[int, int], width: int) -> tuple[int, int]:
    """Choose a minimum-norm lift in the centred hexagonal cell.

    Searching the centred representative and its eight nearest lattice
    translates is sufficient for these small powers of two. Ties are broken
    lexicographically and are not claimed to reproduce the paper's exact
    bit-level canonicalization convention.
    """
    modulus = 1 << width
    a0, b0 = centered(residue[0], modulus), centered(residue[1], modulus)
    candidates = []
    for da in (-1, 0, 1):
        for db in (-1, 0, 1):
            candidate = (a0 + da * modulus, b0 + db * modulus)
            candidates.append((eisenstein_norm(candidate), candidate[0], candidate[1]))
    _, a, b = min(candidates)
    return a, b


def enumerate_ring_orbits(width: int) -> list[tuple[tuple[int, int], list[tuple[int, int]]]]:
    """Enumerate the six-unit orbits in Z[omega]/2**W."""
    if width not in (2, 3):
        raise ValueError("toy synthesis supports widths 2 and 3")
    modulus = 1 << width
    unseen = {(a, b) for a in range(modulus) for b in range(modulus)}
    result = []
    while unseen:
        seed = min(unseen)
        orbit = sorted({unit_action_mod(seed, u, modulus) for u in range(6)})
        if not set(orbit).issubset(unseen):
            raise AssertionError("unit orbits overlap")
        unseen.difference_update(orbit)
        result.append((min(orbit), orbit))
    return sorted(result)


def descriptor_word(rep_index: int, unit_index: int, rep_bits: int) -> int:
    """Pack representative address, two unit-power bits, and sign bit."""
    j, sign_bit = divmod(unit_index, 2)
    return rep_index | (j << rep_bits) | (sign_bit << (rep_bits + 2))


def build_ring_data(width: int) -> dict:
    """Build a reversible compact-code map and minimum-norm unit-orbit digits."""
    modulus = 1 << width
    residue_count = modulus * modulus
    orbits = enumerate_ring_orbits(width)
    expected_histogram = {
        1: 1,
        3: 1,
        6: (residue_count - 4) // 6,
    }
    actual_histogram = Counter(len(members) for _, members in orbits)
    if dict(actual_histogram) != expected_histogram:
        raise AssertionError("six-unit orbit-size histogram differs from the formula")

    representatives = []
    residue_to_code = {}
    code_to_descriptor = [None] * residue_count
    digit_by_residue = {}
    lift_by_representative = {}
    offset = 0

    for rep_index, (representative, members) in enumerate(orbits):
        representatives.append(representative)
        lift = ((modulus, 0) if representative == (0, 0)
                else minimum_norm_lift(representative, width))
        lift_by_representative[representative] = lift
        assigned = set()
        for unit_index in range(6):
            member = unit_action_mod(representative, unit_index, modulus)
            if member in assigned:
                continue
            assigned.add(member)
            code = offset + len(assigned) - 1
            residue_to_code[member] = code
            code_to_descriptor[code] = (rep_index, unit_index)
            digit_by_residue[member] = (
                (modulus, 0) if representative == (0, 0)
                else unit_action_integer(lift, unit_index)
            )
        if assigned != set(members):
            raise AssertionError("unit descriptors do not cover their orbit")
        offset += len(members)

    if offset != residue_count or any(x is None for x in code_to_descriptor):
        raise AssertionError("compact code is not a complete permutation")
    permutation = [
        residue_to_code[(a, b)]
        for b in range(modulus)
        for a in range(modulus)
    ]
    if sorted(permutation) != list(range(residue_count)):
        raise AssertionError("residue-to-code mapping is not a permutation")

    return {
        "width": width,
        "modulus": modulus,
        "residue_count": residue_count,
        "orbits": orbits,
        "orbit_histogram": dict(sorted(actual_histogram.items())),
        "representatives": representatives,
        "residue_to_code": residue_to_code,
        "code_to_descriptor": code_to_descriptor,
        "permutation": permutation,
        "digit_by_residue": digit_by_residue,
        "lift_by_representative": lift_by_representative,
    }


def encode_point(point, coordinate_bits: int) -> int:
    """Encode affine coordinates; the all-ones x word denotes infinity."""
    if point is None:
        return (1 << coordinate_bits) - 1
    x, y = point
    return x | (y << coordinate_bits)


def point_for_digit(digit: tuple[int, int], cfg: dict):
    scalar = (digit[0] + digit[1] * cfg["lambda"]) % cfg["group_order"]
    return point_mul(scalar, cfg["generator"], cfg["field_prime"],
                     cfg["curve_b"], cfg["group_order"])


def append_representative_qrom(
    representatives: list[tuple[int, int]],
    lifts: dict,
    cfg: dict,
    width: int,
    rep_wires: list[int],
    temp_wires: list[int],
    ancillas: list[int],
) -> list[tuple]:
    """XOR the representative point table into a clean temporary register."""
    modulus = 1 << width
    coordinate_bits = cfg["coordinate_bits"]
    gates = []
    current_negative = 0
    address_mask = (1 << len(rep_wires)) - 1
    # Visit valid addresses in Gray-code order; skip unused address words.
    for gray_index in range(1 << len(rep_wires)):
        rep_index = gray_index ^ (gray_index >> 1)
        if rep_index >= len(representatives):
            continue
        desired_negative = (~rep_index) & address_mask
        transition = current_negative ^ desired_negative
        for bit, wire in enumerate(rep_wires):
            if transition & (1 << bit):
                gates.append(x_gate(wire))
        representative = representatives[rep_index]
        lift = lifts[representative]
        digit = (modulus, 0) if representative == (0, 0) else lift
        point_word = encode_point(point_for_digit(digit, cfg), coordinate_bits)
        for bit, wire in enumerate(temp_wires):
            if point_word & (1 << bit):
                append_mcx(gates, rep_wires, wire, ancillas)
        current_negative = desired_negative
    for bit, wire in enumerate(rep_wires):
        if current_negative & (1 << bit):
            gates.append(x_gate(wire))
    return gates


def append_controlled_unit_transform(
    cfg: dict,
    temp_wires: list[int],
    j_wires: list[int],
    sign_wire: int,
    output_wires: list[int],
    ancillas: list[int],
) -> list[tuple]:
    """Apply +/-phi**j to a point using exact Boolean ANF lookup networks."""
    p = cfg["field_prime"]
    beta = cfg["beta"]
    coordinate_bits = cfg["coordinate_bits"]
    coordinate_mask = (1 << coordinate_bits) - 1
    infinity_x = coordinate_mask
    gates = []

    x_inputs = temp_wires[:coordinate_bits] + j_wires
    for output_bit, target in enumerate(output_wires[:coordinate_bits]):
        truth = []
        for value in range(1 << len(x_inputs)):
            x = value & coordinate_mask
            j = (value >> coordinate_bits) & 3
            if x == infinity_x or x >= p or j >= 3:
                transformed_x = x
            else:
                transformed_x = pow(beta, j, p) * x % p
            truth.append((transformed_x >> output_bit) & 1)
        append_anf(gates, x_inputs, target, truth, ancillas)

    y_inputs = temp_wires[coordinate_bits:] + [sign_wire]
    for output_bit, target in enumerate(output_wires[coordinate_bits:]):
        truth = []
        for value in range(1 << len(y_inputs)):
            y = value & coordinate_mask
            sign_bit = (value >> coordinate_bits) & 1
            transformed_y = (
                y if y >= p or sign_bit == 0 else (-y) % p
            )
            truth.append((transformed_y >> output_bit) & 1)
        append_anf(gates, y_inputs, target, truth, ancillas)
    return gates


def build_orbit_circuit(width: int, data: dict) -> tuple[list[tuple], dict]:
    cfg = CURVES[width]
    input_bits = 2 * width
    point_bits = 2 * cfg["coordinate_bits"]
    rep_bits = (len(data["representatives"]) - 1).bit_length()
    input_wires = list(range(input_bits))
    descriptor_wires = list(range(input_bits, input_bits + rep_bits + 3))
    rep_wires = descriptor_wires[:rep_bits]
    j_wires = descriptor_wires[rep_bits:rep_bits + 2]
    sign_wire = descriptor_wires[-1]
    temp_start = descriptor_wires[-1] + 1
    temp_wires = list(range(temp_start, temp_start + point_bits))
    output_start = temp_wires[-1] + 1
    output_wires = list(range(output_start, output_start + point_bits))
    ancilla_count = max(input_bits - 2, cfg["coordinate_bits"], 1)
    ancillas = list(range(output_wires[-1] + 1,
                          output_wires[-1] + 1 + ancilla_count))
    qubit_count = ancillas[-1] + 1

    canonicalization = synthesize_permutation(
        data["permutation"], input_bits, ancillas
    )
    decoder = []
    for output_bit, target in enumerate(descriptor_wires):
        truth = []
        for descriptor in data["code_to_descriptor"]:
            rep_index, unit_index = descriptor
            word = descriptor_word(rep_index, unit_index, rep_bits)
            truth.append((word >> output_bit) & 1)
        append_anf(decoder, input_wires, target, truth, ancillas)

    representative_lookup = append_representative_qrom(
        data["representatives"], data["lift_by_representative"], cfg, width,
        rep_wires, temp_wires, ancillas,
    )
    unit_transform = append_controlled_unit_transform(
        cfg, temp_wires, j_wires, sign_wire, output_wires, ancillas
    )
    gates = (
        canonicalization + decoder + representative_lookup + unit_transform
        + list(reversed(representative_lookup))
        + list(reversed(decoder))
        + list(reversed(canonicalization))
    )
    components = {
        "canonicalization_one_direction": canonicalization,
        "descriptor_decode_one_direction": decoder,
        "representative_lookup_one_direction": representative_lookup,
        "controlled_curve_unit_transform": unit_transform,
    }
    layout = {
        "input": input_wires,
        "descriptor": descriptor_wires,
        "temporary_point": temp_wires,
        "output_point": output_wires,
        "ancillas": ancillas,
        "logical_qubits": qubit_count,
    }
    return gates, {"components": components, "layout": layout}


def build_direct_circuit(width: int, data: dict) -> tuple[list[tuple], dict]:
    """Naive exact table from every ring residue directly to its digit point."""
    cfg = CURVES[width]
    modulus = 1 << width
    input_bits = 2 * width
    point_bits = 2 * cfg["coordinate_bits"]
    input_wires = list(range(input_bits))
    output_wires = list(range(input_bits, input_bits + point_bits))
    ancilla_count = max(input_bits - 2, cfg["coordinate_bits"], 1)
    ancillas = list(range(output_wires[-1] + 1,
                          output_wires[-1] + 1 + ancilla_count))
    gates = []
    current_negative = 0
    address_mask = (1 << input_bits) - 1
    for gray_index in range(1 << input_bits):
        address = gray_index ^ (gray_index >> 1)
        desired_negative = (~address) & address_mask
        transition = current_negative ^ desired_negative
        for bit, wire in enumerate(input_wires):
            if transition & (1 << bit):
                gates.append(x_gate(wire))
        a = address & (modulus - 1)
        b = (address >> width) & (modulus - 1)
        digit = data["digit_by_residue"][(a, b)]
        point_word = encode_point(point_for_digit(digit, cfg),
                                  cfg["coordinate_bits"])
        for bit, wire in enumerate(output_wires):
            if point_word & (1 << bit):
                append_mcx(gates, input_wires, wire, ancillas)
        current_negative = desired_negative
    for bit, wire in enumerate(input_wires):
        if current_negative & (1 << bit):
            gates.append(x_gate(wire))
    return gates, {
        "input": input_wires,
        "output_point": output_wires,
        "ancillas": ancillas,
        "logical_qubits": ancillas[-1] + 1,
    }


def verify_circuits(width: int, data: dict,
                    direct: list[tuple], orbit: list[tuple],
                    direct_layout: dict, orbit_layout: dict) -> dict:
    modulus = 1 << width
    residue_count = modulus * modulus
    cfg = CURVES[width]
    input_wires = orbit_layout["input"]
    output_wires = orbit_layout["output_point"]
    scratch = (orbit_layout["descriptor"] + orbit_layout["temporary_point"]
               + orbit_layout["ancillas"])
    direct_output = direct_layout["output_point"]
    direct_scratch = direct_layout["ancillas"]
    point_mask = (1 << len(output_wires)) - 1
    inverse_checks = 0
    nonzero_xor_checks = 0

    for index in range(residue_count):
        a = index & (modulus - 1)
        b = (index >> width) & (modulus - 1)
        digit = data["digit_by_residue"][(a, b)]
        expected = encode_point(point_for_digit(digit, cfg),
                                cfg["coordinate_bits"])
        prior = (index * 37 + 0x1234) & point_mask

        direct_initial = index
        for bit, wire in enumerate(direct_output):
            if prior & (1 << bit):
                direct_initial |= 1 << wire
        direct_result = apply_circuit(direct_initial, direct)
        if register_value(direct_result, direct_layout["input"]) != index:
            raise AssertionError("direct QROM changed its input")
        if register_value(direct_result, direct_output) != (prior ^ expected):
            raise AssertionError("direct QROM returned the wrong point")
        if register_value(direct_result, direct_scratch) != 0:
            raise AssertionError("direct QROM left dirty ancillas")

        orbit_initial = index
        for bit, wire in enumerate(output_wires):
            if prior & (1 << bit):
                orbit_initial |= 1 << wire
        orbit_result = apply_circuit(orbit_initial, orbit)
        if register_value(orbit_result, input_wires) != index:
            raise AssertionError("orbit QROM changed its input")
        if register_value(orbit_result, output_wires) != (prior ^ expected):
            raise AssertionError("orbit QROM returned the wrong digit point")
        if register_value(orbit_result, scratch) != 0:
            raise AssertionError("orbit QROM left dirty descriptor/scratch")
        if apply_circuit(orbit_result, list(reversed(orbit))) != orbit_initial:
            raise AssertionError("orbit QROM inverse failed")
        if apply_circuit(direct_result, list(reversed(direct))) != direct_initial:
            raise AssertionError("direct QROM inverse failed")
        inverse_checks += 1
        nonzero_xor_checks += 1

    branch_outputs = {}
    for index in (0, 1, residue_count - 1):
        final = apply_circuit(index, orbit)
        if final in branch_outputs:
            raise AssertionError("distinct basis branches collided")
        branch_outputs[final] = index

    return {
        "direct_basis_inputs_checked": residue_count,
        "orbit_basis_inputs_checked": residue_count,
        "inverse_restores_every_basis_case": inverse_checks == residue_count,
        "nonzero_xor_targets_checked": nonzero_xor_checks,
        "all_descriptor_and_point_scratch_clean": True,
        "three_branch_basis_permutation_preserved": len(branch_outputs) == 3,
        "all_outputs_match_minimum_norm_digit_points": True,
        "physical_superposition_simulator_used": False,
    }


def verify_digit_properties(width: int, data: dict) -> dict:
    modulus = 1 << width
    checks = 0
    for b in range(modulus):
        for a in range(modulus):
            digit = data["digit_by_residue"][(a, b)]
            if (digit[0] - a) % modulus or (digit[1] - b) % modulus:
                raise AssertionError("digit is not congruent to its ring residue")
            if (a, b) != (0, 0):
                a0, b0 = centered(a, modulus), centered(b, modulus)
                minimum = min(
                    eisenstein_norm((a0 + da * modulus, b0 + db * modulus))
                    for da in range(-2, 3)
                    for db in range(-2, 3)
                )
                if eisenstein_norm(digit) != minimum:
                    raise AssertionError("nonzero digit is not a minimum-norm lift")
                checks += 1
    zero_digit = data["digit_by_residue"][(0, 0)]
    if zero_digit != (modulus, 0):
        raise AssertionError("zero residue must use the nonzero 2**W lift")
    return {
        "all_digits_congruent_to_input_residues": True,
        "nonzero_minimum_norm_lifts_checked": checks,
        "zero_class_uses_nonzero_modulus_lift": True,
        "zero_class_digit": list(zero_digit),
    }


def build_width_report(width: int) -> dict:
    cfg = CURVES[width]
    data = build_ring_data(width)
    curve_check = verify_curve_automorphisms(width)
    digit_check = verify_digit_properties(width, data)
    orbit_gates, orbit_meta = build_orbit_circuit(width, data)
    direct_gates, direct_layout = build_direct_circuit(width, data)
    verification = verify_circuits(
        width, data, direct_gates, orbit_gates,
        direct_layout, orbit_meta["layout"],
    )
    direct_counts = gate_counts(direct_gates, direct_layout["logical_qubits"])
    orbit_counts = gate_counts(
        orbit_gates, orbit_meta["layout"]["logical_qubits"]
    )
    component_counts = {
        name: gate_counts(gates, orbit_meta["layout"]["logical_qubits"])
        for name, gates in orbit_meta["components"].items()
    }
    modulus = 1 << width
    residue_count = modulus * modulus
    orbit_points = len(data["representatives"])
    signed_points = residue_count // 2
    return {
        "width_per_coordinate": width,
        "curve": {
            "field_prime": cfg["field_prime"],
            "curve": f"y^2 = x^3 + {cfg['curve_b']} over F_{cfg['field_prime']}",
            "group_order": cfg["group_order"],
            "generator": list(cfg["generator"]),
            "beta": cfg["beta"],
            "lambda": cfg["lambda"],
            "coordinate_bits": cfg["coordinate_bits"],
            "point_encoding": "x || y; all-ones x word with y=0 denotes infinity",
            "automorphism_verification": curve_check,
        },
        "ring": {
            "ring": "Z[omega]/2**W, omega^2+omega+1=0",
            "modulus": modulus,
            "residues": residue_count,
            "orbit_histogram": {
                str(k): v for k, v in data["orbit_histogram"].items()
            },
            "representatives": [list(x) for x in data["representatives"]],
            "representative_lifts": {
                f"{a},{b}": list(lift)
                for (a, b), lift in data["lift_by_representative"].items()
            },
            "direct_table_points": residue_count,
            "signed_half_table_points": signed_points,
            "unit_orbit_table_points": orbit_points,
            "unit_orbit_reduction_vs_direct_percent": (
                100 * (residue_count - orbit_points) / residue_count
            ),
            "unit_orbit_reduction_vs_signed_percent": (
                100 * (signed_points - orbit_points) / signed_points
            ),
            "digit_properties": digit_check,
        },
        "circuits": {
            "direct": {
                "logical_qubits": direct_layout["logical_qubits"],
                "gates": direct_counts,
                "method": "direct residue-to-minimum-norm-digit-point QROM",
            },
            "orbit_compressed": {
                "logical_qubits": orbit_meta["layout"]["logical_qubits"],
                "gates": orbit_counts,
                "component_gate_counts": {
                    name: counts["total_listed_gates"]
                    for name, counts in component_counts.items()
                },
                "component_toffoli_counts": {
                    name: counts["toffoli"]
                    for name, counts in component_counts.items()
                },
                "component_asap_depths": {
                    name: counts["asap_depth_all_to_all_emitted_order_upper_bound"]
                    for name, counts in component_counts.items()
                },
                "method": (
                    "reversible residue-to-compact-orbit-code permutation; "
                    "descriptor decode; representative-point QROM; controlled "
                    "curve unit; complete uncomputation"
                ),
            },
        },
        "comparison": {
            "orbit_to_direct_toffoli_factor": (
                orbit_counts["toffoli"] / direct_counts["toffoli"]
            ),
            "orbit_to_direct_total_gate_factor": (
                orbit_counts["total_listed_gates"]
                / direct_counts["total_listed_gates"]
            ),
            "orbit_to_direct_asap_depth_factor": (
                orbit_counts["asap_depth_all_to_all_emitted_order_upper_bound"]
                / direct_counts["asap_depth_all_to_all_emitted_order_upper_bound"]
            ),
            "orbit_uses_more_logical_qubits": (
                orbit_meta["layout"]["logical_qubits"]
                > direct_layout["logical_qubits"]
            ),
        },
        "verification": verification,
        "method_limits": [
            "This is a small finite-ring and toy-curve QROM, not a complete Shor run.",
            "The lexicographic orbit representative is a reversible alternative, not the paper's valuation/bit-extraction canonicalizer.",
            "The minimum-norm lift is found by exhaustive search over the centred representative and its eight nearest lattice translates.",
            "The controlled unit is synthesized as Boolean ANF networks, not the paper's forward-ripple measured-carry implementation.",
            "The ASAP depth preserves emitted gate order, assumes all-to-all connectivity, and assigns unit cost to X, CNOT, and primitive Toffoli.",
            "Toffoli counts are logical gate-list counts; the 7-T-per-Toffoli number is only a naive upper estimate, not a compiled T count.",
            "No point-addition accumulator, semiclassical QFT, phase correction, measurement-based cleanup, or full Shor period finding is included.",
            "No physical QPU execution is performed.",
        ],
        "safety": {
            "real_secp256k1_scalar_search_performed": False,
            "private_key_material_generated_or_stored": False,
            "transactions_constructed_or_signed": False,
            "physical_qpu_jobs_submitted": False,
        },
    }


def build_report(widths: tuple[int, ...] = (2, 3)) -> dict:
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "exact reversible toy Eisenstein-ring orbit QROM and minimum-norm "
            "digit verification; no cryptographic key search or QPU execution"
        ),
        "source": "https://arxiv.org/abs/2611.31585",
        "widths": {str(width): build_width_report(width) for width in widths},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", choices=("2", "3", "all"), default="all")
    parser.add_argument(
        "--output", type=Path,
        default=Path("reports/toy_eisenstein_ring_qrom.json"),
    )
    args = parser.parse_args()
    widths = (2, 3) if args.width == "all" else (int(args.width),)
    report = build_report(widths)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
