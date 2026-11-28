"""Exact reversible six-unit orbit QROM on a tiny j=0 elliptic curve.

This compares a direct scalar-to-point table with an orbit-coded table plus
canonicalization, representative lookup, and the curve automorphism. It is a
toy circuit study, not a Shor circuit or a secp256k1 key search.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts.toy_glv_decomposition import find_glv_toy_curve, scalar_mul
except ModuleNotFoundError:
    from toy_glv_decomposition import find_glv_toy_curve, scalar_mul


FIELD_P = 7
CURVE_B = 3
CURVE = find_glv_toy_curve(FIELD_P, CURVE_B)
GROUP_ORDER = CURVE["q"]
GENERATOR = tuple(CURVE["P"])
BETA = CURVE["beta"]
LAMBDA = CURVE["lambda"]
INPUT_BITS = 4
POINT_BITS = 6
REPRESENTATIVES = [0, 1, 2]
REP_TO_CODE = {0: 0, 1: 1, 2: 3}
INVALID_REP_CODE = 2

# Orbit circuit register layout.
INPUT = list(range(0, 4))
REP = [4, 5]
J_BITS = [6, 7]
SIGN = 8
DESCRIPTOR = REP + J_BITS + [SIGN]
TEMP_POINT = list(range(9, 15))
OUTPUT_POINT = list(range(15, 21))
ANCILLAS = [21, 22, 23]
ORBIT_QUBITS = 24

# Direct table circuit register layout.
DIRECT_INPUT = list(range(0, 4))
DIRECT_OUTPUT = list(range(4, 10))
DIRECT_ANCILLAS = [10, 11]
DIRECT_QUBITS = 12


def encode_point(point) -> int:
    """Encode x and y in three bits each; x=7,y=0 denotes infinity."""
    if point is None:
        return 7
    x, y = point
    return x | (y << 3)


def point_table() -> list[int]:
    return [encode_point(scalar_mul(k, GENERATOR, FIELD_P, CURVE_B))
            for k in range(GROUP_ORDER)]


def scalar_orbits() -> list[tuple[int, list[int]]]:
    units = [(pow(LAMBDA, j, GROUP_ORDER), sign)
             for j in range(3) for sign in (1, -1)]
    unseen = set(range(GROUP_ORDER))
    result = []
    while unseen:
        seed = min(unseen)
        orbit = sorted({(sign * unit * seed) % GROUP_ORDER
                        for unit, sign in units})
        result.append((min(orbit), orbit))
        unseen.difference_update(orbit)
    return sorted(result)


ORBIT_DATA = scalar_orbits()


def scalar_to_orbit_code(scalar: int) -> int:
    """Map t to a reversible four-bit code for (orbit representative, unit)."""
    if not 0 <= scalar < GROUP_ORDER:
        raise ValueError("scalar is outside the toy group")
    if scalar == 0:
        return 0
    representative = next(rep for rep, members in ORBIT_DATA
                          if scalar in members)
    rep_index = [rep for rep, _ in ORBIT_DATA].index(representative)
    unit_index = next(
        2 * j + (0 if sign == 1 else 1)
        for j in range(3) for sign in (1, -1)
        if (sign * pow(LAMBDA, j, GROUP_ORDER) * representative) % GROUP_ORDER == scalar
    )
    return 1 + 6 * (rep_index - 1) + unit_index


CODE_MAP = {t: scalar_to_orbit_code(t) for t in range(GROUP_ORDER)}
PERMUTATION = [CODE_MAP.get(t, t) for t in range(1 << INPUT_BITS)]


def decoder_value(code: int) -> tuple[int, int, int, int, int]:
    """Return rep-code bits, unit-power bits, and sign bit."""
    if code == 0:
        rep_code, j, sign = 0, 0, 0
    elif 1 <= code <= 12:
        rep_index = 1 + (code - 1) // 6
        rep_code = REP_TO_CODE[rep_index]
        unit_index = (code - 1) % 6
        j, sign = divmod(unit_index, 2)
    else:
        # Invalid scalar encodings address no representative-table row.
        rep_code, j, sign = INVALID_REP_CODE, 0, 0
    return (rep_code & 1, (rep_code >> 1) & 1,
            j & 1, (j >> 1) & 1, sign)


def x_gate(target: int) -> tuple:
    return ("x", target)


def cnot_gate(control: int, target: int) -> tuple:
    return ("cnot", control, target)


def toffoli_gate(control_a: int, control_b: int, target: int) -> tuple:
    return ("toffoli", control_a, control_b, target)


def append_mcx(gates: list[tuple], controls: list[int], target: int,
               ancillas: list[int]) -> None:
    """Append an exact positive multi-controlled X using clean Toffoli ancillas."""
    controls = list(controls)
    count = len(controls)
    if count == 0:
        gates.append(x_gate(target))
        return
    if count == 1:
        gates.append(cnot_gate(controls[0], target))
        return
    if count == 2:
        gates.append(toffoli_gate(controls[0], controls[1], target))
        return
    needed = count - 2
    if len(ancillas) < needed:
        raise ValueError(f"{count}-control X needs {needed} clean ancillas")
    chain = ancillas[:needed]
    gates.append(toffoli_gate(controls[0], controls[1], chain[0]))
    for index in range(2, count - 1):
        gates.append(toffoli_gate(chain[index - 2], controls[index],
                                  chain[index - 1]))
    gates.append(toffoli_gate(chain[-1], controls[-1], target))
    for index in range(count - 2, 1, -1):
        gates.append(toffoli_gate(chain[index - 2], controls[index],
                                  chain[index - 1]))
    gates.append(toffoli_gate(controls[0], controls[1], chain[0]))


def append_mcx_pattern(gates: list[tuple], controls: list[int],
                       values: list[int], target: int,
                       ancillas: list[int]) -> None:
    negative = [wire for wire, value in zip(controls, values) if value == 0]
    gates.extend(x_gate(wire) for wire in negative)
    append_mcx(gates, controls, target, ancillas)
    gates.extend(x_gate(wire) for wire in reversed(negative))


def anf_coefficients(values: list[int], input_count: int) -> list[int]:
    """Return monomial masks for a Boolean function's algebraic normal form."""
    coefficients = list(values)
    for bit in range(input_count):
        for mask in range(1 << input_count):
            if mask & (1 << bit):
                coefficients[mask] ^= coefficients[mask ^ (1 << bit)]
    return [mask for mask, coefficient in enumerate(coefficients) if coefficient]


def append_anf(gates: list[tuple], input_wires: list[int], target: int,
               truth_table: list[int], ancillas: list[int]) -> list[int]:
    terms = anf_coefficients(truth_table, len(input_wires))
    for mask in terms:
        controls = [wire for bit, wire in enumerate(input_wires)
                    if mask & (1 << bit)]
        append_mcx(gates, controls, target, ancillas)
    return terms


def permutation_cycles(permutation: list[int]) -> list[list[int]]:
    if sorted(permutation) != list(range(len(permutation))):
        raise ValueError("mapping must be a permutation")
    seen = set()
    cycles = []
    for start in range(len(permutation)):
        if start in seen:
            continue
        current = start
        cycle = []
        while current not in seen:
            seen.add(current)
            cycle.append(current)
            current = permutation[current]
        if current != start:
            raise AssertionError("permutation cycle did not close")
        if len(cycle) > 1:
            cycles.append(cycle)
    return cycles


def gray_path(start: int, finish: int, width: int) -> list[int]:
    path = [start]
    current = start
    for bit in range(width):
        if (start ^ finish) & (1 << bit):
            current ^= 1 << bit
            path.append(current)
    return path


def append_adjacent_swap(gates: list[tuple], left: int, right: int,
                         width: int, ancillas: list[int]) -> None:
    difference = left ^ right
    if difference == 0 or difference & (difference - 1):
        raise ValueError("adjacent states must differ in exactly one bit")
    target_bit = difference.bit_length() - 1
    controls = [bit for bit in range(width) if bit != target_bit]
    values = [(left >> bit) & 1 for bit in controls]
    append_mcx_pattern(gates, controls, values, target_bit, ancillas)


def append_transposition(gates: list[tuple], left: int, right: int,
                         width: int, ancillas: list[int]) -> None:
    path = gray_path(left, right, width)
    edges = list(zip(path, path[1:]))
    # Forward along the path, then backward without the final edge swaps
    # exactly the two endpoints and restores every intermediate basis state.
    sequence = edges + list(reversed(edges[:-1]))
    for first, second in sequence:
        append_adjacent_swap(gates, first, second, width, ancillas)


def synthesize_permutation(permutation: list[int], width: int,
                           ancillas: list[int]) -> list[tuple]:
    gates = []
    for cycle in permutation_cycles(permutation):
        anchor = min(
            cycle,
            key=lambda value: (
                sum(2 * (value ^ other).bit_count() - 1
                    for other in cycle if other != value),
                value,
            ),
        )
        offset = cycle.index(anchor)
        rotated = cycle[offset:] + cycle[:offset]
        for other in rotated[1:]:
            append_transposition(gates, anchor, other, width, ancillas)
    return gates


def append_decoder_gates() -> list[tuple]:
    gates = []
    for output_bit, target in enumerate(DESCRIPTOR):
        truth = [decoder_value(code)[output_bit]
                 for code in range(1 << INPUT_BITS)]
        append_anf(gates, INPUT, target, truth, ANCILLAS)
    return gates


def append_representative_qrom() -> list[tuple]:
    gates = []
    rows = [
        (0, encode_point(None)),
        (1, encode_point(GENERATOR)),
        (3, encode_point(scalar_mul(2, GENERATOR, FIELD_P, CURVE_B))),
    ]
    current_negative = 0
    for address, value in rows:
        desired_negative = (~address) & 3
        transition = current_negative ^ desired_negative
        for bit, wire in enumerate(REP):
            if transition & (1 << bit):
                gates.append(x_gate(wire))
        for bit, wire in enumerate(TEMP_POINT):
            if value & (1 << bit):
                gates.append(toffoli_gate(REP[0], REP[1], wire))
        current_negative = desired_negative
    for bit, wire in enumerate(REP):
        if current_negative & (1 << bit):
            gates.append(x_gate(wire))
    return gates


def append_unit_transform() -> list[tuple]:
    gates = []
    x_input, y_input = TEMP_POINT[:3], TEMP_POINT[3:]
    x_output, y_output = OUTPUT_POINT[:3], OUTPUT_POINT[3:]

    for output_bit, target in enumerate(x_output):
        truth = []
        for value in range(32):
            x = value & 7
            j = ((value >> 3) & 1) + 2 * ((value >> 4) & 1)
            transformed = (
                x if x >= FIELD_P or j >= 3
                else (pow(BETA, j, FIELD_P) * x) % FIELD_P
            )
            truth.append((transformed >> output_bit) & 1)
        append_anf(gates, x_input + J_BITS, target, truth, ANCILLAS)

    for output_bit, target in enumerate(y_output):
        truth = []
        for value in range(16):
            y = value & 7
            sign = (value >> 3) & 1
            transformed = (
                y if y >= FIELD_P or sign == 0 else (-y) % FIELD_P
            )
            truth.append((transformed >> output_bit) & 1)
        append_anf(gates, y_input + [SIGN], target, truth, ANCILLAS)
    return gates


def build_orbit_circuit() -> tuple[list[tuple], dict]:
    canonicalization = synthesize_permutation(PERMUTATION, INPUT_BITS, ANCILLAS)
    decoder = append_decoder_gates()
    representative_lookup = append_representative_qrom()
    unit_transform = append_unit_transform()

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
    return gates, components


def build_direct_circuit() -> list[tuple]:
    gates = []
    table = point_table()
    current_negative = 0
    for address, value in enumerate(table):
        desired_negative = (~address) & ((1 << INPUT_BITS) - 1)
        transition = current_negative ^ desired_negative
        for bit, wire in enumerate(DIRECT_INPUT):
            if transition & (1 << bit):
                gates.append(x_gate(wire))
        gates.append(toffoli_gate(DIRECT_INPUT[0], DIRECT_INPUT[1],
                                  DIRECT_ANCILLAS[0]))
        gates.append(toffoli_gate(DIRECT_ANCILLAS[0], DIRECT_INPUT[2],
                                  DIRECT_ANCILLAS[1]))
        for bit, wire in enumerate(DIRECT_OUTPUT):
            if value & (1 << bit):
                gates.append(toffoli_gate(DIRECT_ANCILLAS[1],
                                          DIRECT_INPUT[3], wire))
        gates.append(toffoli_gate(DIRECT_ANCILLAS[0], DIRECT_INPUT[2],
                                  DIRECT_ANCILLAS[1]))
        gates.append(toffoli_gate(DIRECT_INPUT[0], DIRECT_INPUT[1],
                                  DIRECT_ANCILLAS[0]))
        current_negative = desired_negative
    for bit, wire in enumerate(DIRECT_INPUT):
        if current_negative & (1 << bit):
            gates.append(x_gate(wire))
    return gates


def apply_gate(state: int, gate: tuple) -> int:
    if gate[0] == "x":
        return state ^ (1 << gate[1])
    if gate[0] == "cnot":
        _, control, target = gate
        return state ^ ((1 << target) if (state >> control) & 1 else 0)
    if gate[0] == "toffoli":
        _, first, second, target = gate
        active = ((state >> first) & 1) and ((state >> second) & 1)
        return state ^ ((1 << target) if active else 0)
    raise ValueError(f"unsupported gate {gate[0]}")


def apply_circuit(state: int, gates: list[tuple]) -> int:
    for gate in gates:
        state = apply_gate(state, gate)
    return state


def register_value(state: int, wires: list[int]) -> int:
    return sum(((state >> wire) & 1) << bit
               for bit, wire in enumerate(wires))


def initial_state(scalar: int, output_word: int, output_wires: list[int]) -> int:
    state = scalar
    for bit, wire in enumerate(output_wires):
        if output_word & (1 << bit):
            state |= 1 << wire
    return state


def verify_circuits(direct: list[tuple], orbit: list[tuple]) -> dict:
    table = point_table()
    orbit_scratch = DESCRIPTOR + TEMP_POINT + ANCILLAS
    direct_checks = 0
    orbit_checks = 0
    inverse_checks = 0
    xor_checks = 0
    for scalar in range(1 << INPUT_BITS):
        expected = table[scalar] if scalar < GROUP_ORDER else 0
        prior = ((scalar * 7) ^ 0x2B) & ((1 << POINT_BITS) - 1)

        direct_initial = initial_state(scalar, prior, DIRECT_OUTPUT)
        direct_result = apply_circuit(direct_initial, direct)
        if register_value(direct_result, DIRECT_INPUT) != scalar:
            raise AssertionError("direct QROM changed its input")
        if register_value(direct_result, DIRECT_OUTPUT) != (prior ^ expected):
            raise AssertionError("direct QROM returned the wrong point")
        if register_value(direct_result, DIRECT_ANCILLAS) != 0:
            raise AssertionError("direct QROM left dirty ancillas")
        if apply_circuit(direct_result, list(reversed(direct))) != direct_initial:
            raise AssertionError("direct QROM inverse failed")
        direct_checks += 1

        orbit_initial = initial_state(scalar, prior, OUTPUT_POINT)
        orbit_result = apply_circuit(orbit_initial, orbit)
        if register_value(orbit_result, INPUT) != scalar:
            raise AssertionError("orbit QROM changed its input")
        if register_value(orbit_result, OUTPUT_POINT) != (prior ^ expected):
            raise AssertionError("orbit QROM returned the wrong point")
        if register_value(orbit_result, orbit_scratch) != 0:
            raise AssertionError("orbit QROM left dirty scratch")
        if apply_circuit(orbit_result, list(reversed(orbit))) != orbit_initial:
            raise AssertionError("orbit QROM inverse failed")
        orbit_checks += 1
        inverse_checks += 1
        xor_checks += 1

    # A sparse two-branch state checks coherent basis-map behavior and absence
    # of collisions; the reversible gate list acts linearly on this state.
    branches = {1: 1, 2: 1}
    transformed = {}
    for scalar, amplitude in branches.items():
        initial = initial_state(scalar, 0, OUTPUT_POINT)
        final = apply_circuit(initial, orbit)
        if final in transformed:
            raise AssertionError("orbit QROM merged two distinct input branches")
        transformed[final] = amplitude
    if len(transformed) != 2 or list(transformed.values()) != [1, 1]:
        raise AssertionError("two-branch superposition was not preserved")

    return {
        "direct_basis_inputs_checked": direct_checks,
        "orbit_basis_inputs_checked": orbit_checks,
        "valid_curve_scalars_checked": GROUP_ORDER,
        "invalid_four_bit_encodings_left_with_zero_output": (1 << INPUT_BITS) - GROUP_ORDER,
        "input_register_preserved": True,
        "all_scratch_and_ancillas_clean": True,
        "inverse_restores_every_basis_case": inverse_checks == (1 << INPUT_BITS),
        "nonzero_xor_targets_checked": xor_checks,
        "two_branch_superposition_preserved": True,
        "all_outputs_match_classical_scalar_multiplication": True,
    }


def asap_schedule(gates: list[tuple], qubit_count: int) -> list[int]:
    """Assign greedy earliest-start layers for the emitted gate order.

    Gates sharing a wire cannot occupy the same layer. This is an all-to-all,
    primitive-gate schedule: X, CNOT, and Toffoli each cost one layer. It is a
    valid schedule for this gate list, not an optimized or routed circuit depth.
    """
    if not isinstance(qubit_count, int) or qubit_count < 1:
        raise ValueError("qubit_count must be a positive integer")
    arities = {"x": 1, "cnot": 2, "toffoli": 3}
    last_layer = [0] * qubit_count
    assigned_layers = []
    for gate in gates:
        if not isinstance(gate, tuple) or not gate or gate[0] not in arities:
            raise ValueError("unsupported or malformed gate")
        wires = gate[1:]
        if len(wires) != arities[gate[0]]:
            raise ValueError("gate has the wrong number of wires")
        if len(set(wires)) != len(wires):
            raise ValueError("a gate cannot use the same wire more than once")
        if any(not isinstance(wire, int) or wire < 0 or wire >= qubit_count
               for wire in wires):
            raise ValueError("gate wire is outside the declared register")
        layer = 1 + max(last_layer[wire] for wire in wires)
        for wire in wires:
            last_layer[wire] = layer
        assigned_layers.append(layer)
    return assigned_layers


def gate_counts(gates: list[tuple], qubit_count: int) -> dict:
    counts = Counter(gate[0] for gate in gates)
    layers = asap_schedule(gates, qubit_count)
    layer_sizes = Counter(layers)
    layers_by_type = {
        gate_type: len({
            layer for gate, layer in zip(gates, layers)
            if gate[0] == gate_type
        })
        for gate_type in ("x", "cnot", "toffoli")
    }
    return {
        "toffoli": counts["toffoli"],
        "cnot": counts["cnot"],
        "x": counts["x"],
        "total_listed_gates": len(gates),
        "naive_7t_per_toffoli_upper_estimate": 7 * counts["toffoli"],
        "t_count_is_compiled_or_measured": False,
        "asap_depth_all_to_all_emitted_order_upper_bound": max(layers, default=0),
        "depth_model": (
            "greedy earliest-start schedule preserving emitted gate order; "
            "X, CNOT, and primitive Toffoli each count as one layer; "
            "all-to-all connectivity assumed; no gate reordering or routing"
        ),
        "depth_is_optimized_or_hardware_measured": False,
        "maximum_parallel_gates_in_one_layer": max(layer_sizes.values(), default=0),
        "layers_containing_each_gate_type": layers_by_type,
    }


def build_report() -> dict:
    direct = build_direct_circuit()
    orbit, components = build_orbit_circuit()
    verification = verify_circuits(direct, orbit)
    direct_counts = gate_counts(direct, DIRECT_QUBITS)
    orbit_counts = gate_counts(orbit, ORBIT_QUBITS)
    component_toffolis = {
        name: Counter(gate[0] for gate in gates)["toffoli"]
        for name, gates in components.items()
    }
    component_depths = {
        name: gate_counts(gates, ORBIT_QUBITS)[
            "asap_depth_all_to_all_emitted_order_upper_bound"
        ]
        for name, gates in components.items()
    }
    representative_table = []
    for representative, members in ORBIT_DATA:
        representative_table.append({
            "scalar_representative": representative,
            "members": members,
            "representative_point_encoding": encode_point(
                scalar_mul(representative, GENERATOR, FIELD_P, CURVE_B)
            ),
            "orbit_size": len(members),
        })
    table_reduction = 100 * (GROUP_ORDER - len(ORBIT_DATA)) / GROUP_ORDER
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "exact reversible toy six-unit orbit-QROM synthesis and exhaustive "
            "basis-state verification; not a secp256k1 circuit or QPU execution"
        ),
        "toy_curve": {
            "field_prime": FIELD_P,
            "curve_b": CURVE_B,
            "curve": "y^2 = x^3 + 3 over F_7",
            "group_order": GROUP_ORDER,
            "generator": list(GENERATOR),
            "beta": BETA,
            "lambda": LAMBDA,
            "beta_cubed_mod_p": pow(BETA, 3, FIELD_P),
            "lambda_squared_plus_lambda_plus_one_mod_q": (
                LAMBDA * LAMBDA + LAMBDA + 1
            ) % GROUP_ORDER,
            "endomorphism": "phi(x,y)=(beta*x mod 7,y)",
            "unit_action": "t = sign * lambda^j * representative mod 13",
        },
        "orbit_table": {
            "direct_scalar_table_points": GROUP_ORDER,
            "unit_orbit_representative_points": len(ORBIT_DATA),
            "table_point_reduction_percent": table_reduction,
            "representatives": representative_table,
            "all_nonzero_orbits_have_size_six": all(
                len(members) == 6 for rep, members in ORBIT_DATA if rep != 0
            ),
        },
        "circuits": {
            "direct": {
                "logical_qubits": DIRECT_QUBITS,
                "gates": direct_counts,
                "method": (
                    "four-bit scalar-controlled direct lookup of [t]P; "
                    "13 valid rows and three invalid encodings"
                ),
            },
            "orbit_compressed": {
                "logical_qubits": ORBIT_QUBITS,
                "gates": orbit_counts,
                "component_toffolis_one_direction": component_toffolis,
                "component_asap_depths_one_direction": component_depths,
                "method": (
                    "in-place reversible scalar-to-orbit code; ANF descriptor "
                    "decode; three-row representative-point QROM; controlled "
                    "curve automorphism; then complete uncomputation"
                ),
            },
        },
        "comparison": {
            "orbit_table_points_saved": GROUP_ORDER - len(ORBIT_DATA),
            "table_point_reduction_percent": table_reduction,
            "direct_toffolis": direct_counts["toffoli"],
            "orbit_toffolis": orbit_counts["toffoli"],
            "orbit_to_direct_toffoli_factor": (
                orbit_counts["toffoli"] / direct_counts["toffoli"]
            ),
            "direct_asap_depth_all_to_all_emitted_order_upper_bound": (
                direct_counts["asap_depth_all_to_all_emitted_order_upper_bound"]
            ),
            "orbit_asap_depth_all_to_all_emitted_order_upper_bound": (
                orbit_counts["asap_depth_all_to_all_emitted_order_upper_bound"]
            ),
            "orbit_to_direct_asap_depth_factor": (
                orbit_counts["asap_depth_all_to_all_emitted_order_upper_bound"]
                / direct_counts["asap_depth_all_to_all_emitted_order_upper_bound"]
            ),
            "orbit_toffoli_increase_percent": (
                100 * (orbit_counts["toffoli"] - direct_counts["toffoli"])
                / direct_counts["toffoli"]
            ),
            "interpretation": (
                "The compressed table has fewer stored points, but this naive "
                "small-instance circuit costs more Toffolis after canonicalization, "
                "descriptor decoding, automorphism, and uncomputation."
            ),
        },
        "verification": verification,
        "method_limits": [
            "This is a tiny order-13 j=0 curve, not secp256k1.",
            "The toy scalar group has one zero orbit and two nonzero six-element orbits; it does not reproduce the size-three exceptional orbit in Z[omega]/2^W.",
            "This is a reversible scalar-to-point lookup, not Shor period finding or a complete point-addition circuit.",
            "The orbit-coded circuit uses a synthesized four-bit permutation and ANF truth-table circuits; it is not the optimized digit-layer construction in arXiv:2611.31585.",
            "A greedy emitted-order ASAP schedule is reported for each gate list, treating X, CNOT, and primitive Toffoli as one layer with all-to-all connectivity; it is not optimized, routed, or hardware depth.",
            "The comparison omits state preparation for the orbit-coded basis, QFT phases, point-addition core, connectivity routing, fault tolerance, and physical error correction.",
            "The naive 7-T-per-Toffoli number is an accounting upper estimate, not a compiled T count.",
            "No secp256k1 scalar values were enumerated; no private keys were generated or stored; no QPU job was submitted.",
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
    parser.add_argument("--output", type=Path,
                        default=Path("reports/toy_six_unit_orbit_qrom.json"))
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if (
        report["verification"]["all_outputs_match_classical_scalar_multiplication"]
        and report["verification"]["all_scratch_and_ancillas_clean"]
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
