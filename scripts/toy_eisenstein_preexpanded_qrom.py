"""Pre-expanded unit-image QROM for the toy Eisenstein-ring valuation map.

This experiment keeps one canonical representative per six-unit orbit, but
precomputes x, beta*x, beta**2*x, y, and -y in the representative table.
A small controlled-X selection network chooses the requested unit image.

It is a deliberate space-for-Toffoli tradeoff, not the paper's measured-carry
unit gadget or its in-place 340-Toffoli converter.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts.toy_eisenstein_ring_qrom import (
        CURVES,
        append_anf,
        append_mcx,
        apply_circuit,
        build_direct_circuit,
        build_valuation_data,
        build_valuation_orbit_circuit,
        encode_point,
        gate_counts,
        point_for_digit,
        register_value,
        x_gate,
    )
except ModuleNotFoundError:
    from toy_eisenstein_ring_qrom import (
        CURVES,
        append_anf,
        append_mcx,
        apply_circuit,
        build_direct_circuit,
        build_valuation_data,
        build_valuation_orbit_circuit,
        encode_point,
        gate_counts,
        point_for_digit,
        register_value,
        x_gate,
    )


def append_mcx_pattern(
    gates: list[tuple],
    controls: list[int],
    values: list[int],
    target: int,
    ancillas: list[int],
) -> None:
    """Append an exact multi-controlled X with positive or negative controls."""
    if len(controls) != len(values):
        raise ValueError("control and value lists must have equal length")
    if any(value not in (0, 1) for value in values):
        raise ValueError("control values must be bits")
    negative = [wire for wire, value in zip(controls, values) if value == 0]
    gates.extend(x_gate(wire) for wire in negative)
    append_mcx(gates, controls, target, ancillas)
    gates.extend(x_gate(wire) for wire in reversed(negative))


def append_compact_valuation_canonicalizer(
    width: int,
    data: dict,
    input_wires: list[int],
    representative_wires: list[int],
    j_wires: list[int],
    sign_wire: int,
    ancillas: list[int],
) -> list[tuple]:
    """Map each residue to a compact representative index and its unit bits."""
    modulus = data["modulus"]
    representatives = sorted(data["lifts_by_canonical"])
    representative_index = {
        representative: index
        for index, representative in enumerate(representatives)
    }
    rep_bits = len(representative_wires)
    output_wires = representative_wires + j_wires + [sign_wire]
    gates = []

    for output_bit, target in enumerate(output_wires):
        truth = []
        for index in range(data["residue_count"]):
            a = index & (modulus - 1)
            b = (index >> width) & (modulus - 1)
            canonical, j, sign_bit, _ = data["canonical_by_residue"][(a, b)]
            word = (
                representative_index[canonical]
                | (j << rep_bits)
                | (sign_bit << (rep_bits + 2))
            )
            truth.append((word >> output_bit) & 1)
        append_anf(gates, input_wires, target, truth, ancillas)
    return gates


def append_preexpanded_representative_qrom(
    width: int,
    data: dict,
    cfg: dict,
    representative_wires: list[int],
    payload_registers: list[list[int]],
    ancillas: list[int],
) -> list[tuple]:
    """Load x, beta*x, beta**2*x, y, and -y for one canonical representative."""
    modulus = data["modulus"]
    coordinate_bits = cfg["coordinate_bits"]
    address_mask = (1 << len(representative_wires)) - 1
    gates = []
    current_negative = 0
    beta = cfg["beta"]
    p = cfg["field_prime"]

    for gray_index in range(1 << len(representative_wires)):
        representative_index = gray_index ^ (gray_index >> 1)
        if representative_index >= len(data["lifts_by_canonical"]):
            continue

        desired_negative = (~representative_index) & address_mask
        transition = current_negative ^ desired_negative
        for bit, wire in enumerate(representative_wires):
            if transition & (1 << bit):
                gates.append(x_gate(wire))

        representatives = sorted(data["lifts_by_canonical"])
        canonical = representatives[representative_index]
        lift = data["lifts_by_canonical"][canonical]
        digit = (modulus, 0) if canonical == (0, 0) else lift
        point = point_for_digit(digit, cfg)

        if point is None:
            x0 = (1 << coordinate_bits) - 1
            y0 = 0
        else:
            x0, y0 = point

        if x0 < p:
            x1 = beta * x0 % p
            x2 = pow(beta, 2, p) * x0 % p
        else:
            # Preserve the all-ones infinity sentinel under every unit.
            x1 = x2 = x0
        y_negative = (-y0) % p if y0 else 0
        payload_words = (x0, x1, x2, y0, y_negative)

        for register, word in zip(payload_registers, payload_words):
            for bit, wire in enumerate(register):
                if (word >> bit) & 1:
                    append_mcx(gates, representative_wires, wire, ancillas)

        current_negative = desired_negative

    for bit, wire in enumerate(representative_wires):
        if (current_negative >> bit) & 1:
            gates.append(x_gate(wire))
    return gates


def append_preexpanded_unit_select(
    j_wires: list[int],
    sign_wire: int,
    payload_registers: list[list[int]],
    output_x: list[int],
    output_y: list[int],
    ancillas: list[int],
) -> list[tuple]:
    """XOR the selected pre-expanded unit image into a clean output point."""
    x0, x1, x2, y0, y_negative = payload_registers
    gates = []

    for bit, target in enumerate(output_x):
        # j=0 -> x0, j=1 -> beta*x0, j=2 -> beta**2*x0.
        for source, pattern in (
            (x0[bit], [0, 0]),
            (x1[bit], [1, 0]),
            (x2[bit], [0, 1]),
        ):
            append_mcx_pattern(
                gates, j_wires + [source], pattern + [1], target, ancillas
            )

    for bit, target in enumerate(output_y):
        append_mcx_pattern(
            gates, [sign_wire, y0[bit]], [0, 1], target, ancillas
        )
        append_mcx_pattern(
            gates, [sign_wire, y_negative[bit]], [1, 1], target, ancillas
        )
    return gates


def build_preexpanded_valuation_circuit(
    width: int, data: dict
) -> tuple[list[tuple], dict]:
    """Build a compact-descriptor, pre-expanded five-register orbit QROM."""
    cfg = CURVES[width]
    input_bits = 2 * width
    coordinate_bits = cfg["coordinate_bits"]
    representatives = sorted(data["lifts_by_canonical"])
    rep_bits = (len(representatives) - 1).bit_length()

    input_wires = list(range(input_bits))
    descriptor_wires = list(range(input_bits, input_bits + rep_bits + 3))
    representative_wires = descriptor_wires[:rep_bits]
    j_wires = descriptor_wires[rep_bits:rep_bits + 2]
    sign_wire = descriptor_wires[-1]

    cursor = descriptor_wires[-1] + 1
    payload_registers = [
        list(range(cursor + i * coordinate_bits,
                   cursor + (i + 1) * coordinate_bits))
        for i in range(5)
    ]
    cursor += 5 * coordinate_bits
    output_x = list(range(cursor, cursor + coordinate_bits))
    cursor += coordinate_bits
    output_y = list(range(cursor, cursor + coordinate_bits))
    cursor += coordinate_bits

    ancilla_count = max(input_bits - 2, coordinate_bits, rep_bits - 2, 1)
    ancillas = list(range(cursor, cursor + ancilla_count))
    qubit_count = cursor + ancilla_count

    canonicalizer = append_compact_valuation_canonicalizer(
        width, data, input_wires, representative_wires,
        j_wires, sign_wire, ancillas,
    )
    representative_qrom = append_preexpanded_representative_qrom(
        width, data, cfg, representative_wires, payload_registers, ancillas
    )
    unit_select = append_preexpanded_unit_select(
        j_wires, sign_wire, payload_registers, output_x, output_y, ancillas
    )

    gates = (
        canonicalizer
        + representative_qrom
        + unit_select
        + list(reversed(representative_qrom))
        + list(reversed(canonicalizer))
    )
    components = {
        "compact_valuation_canonicalizer_one_direction": canonicalizer,
        "preexpanded_representative_qrom_one_direction": representative_qrom,
        "controlled_unit_select": unit_select,
    }
    layout = {
        "input": input_wires,
        "descriptor": descriptor_wires,
        "representative": representative_wires,
        "unit": j_wires + [sign_wire],
        "payload": payload_registers,
        "output": output_x + output_y,
        "ancillas": ancillas,
        "logical_qubits": qubit_count,
    }
    return gates, {"components": components, "layout": layout}


def verify_preexpanded_valuation_circuit(
    width: int, data: dict, gates: list[tuple], layout: dict
) -> dict:
    """Exhaust every ring residue, arbitrary XOR target, scratch cleanup and inverse."""
    modulus = data["modulus"]
    residue_count = data["residue_count"]
    cfg = CURVES[width]
    coordinate_bits = cfg["coordinate_bits"]
    output_mask = (1 << (2 * coordinate_bits)) - 1
    scratch = (
        layout["descriptor"]
        + [wire for register in layout["payload"] for wire in register]
        + layout["ancillas"]
    )

    for index in range(residue_count):
        a = index & (modulus - 1)
        b = (index >> width) & (modulus - 1)
        digit = data["digit_by_residue"][(a, b)]
        expected = encode_point(point_for_digit(digit, cfg), coordinate_bits)
        prior = (index * 53 + 0x2A35) & output_mask

        initial = index
        for bit, wire in enumerate(layout["output"]):
            if (prior >> bit) & 1:
                initial |= 1 << wire

        result = apply_circuit(initial, gates)
        if register_value(result, layout["input"]) != index:
            raise AssertionError("pre-expanded QROM changed its input residue")
        if register_value(result, layout["output"]) != (prior ^ expected):
            raise AssertionError("pre-expanded QROM returned the wrong point")
        if register_value(result, scratch) != 0:
            raise AssertionError("pre-expanded QROM left dirty descriptor or payload")
        if apply_circuit(result, list(reversed(gates))) != initial:
            raise AssertionError("pre-expanded QROM inverse did not restore its input")

    branches = {}
    for index in (0, 1, residue_count - 1):
        final = apply_circuit(index, gates)
        if final in branches:
            raise AssertionError("pre-expanded QROM merged distinct basis branches")
        branches[final] = index

    return {
        "basis_residues_checked": residue_count,
        "nonzero_xor_targets_checked": residue_count,
        "inverse_restores_every_basis_case": True,
        "all_descriptor_payload_and_ancilla_scratch_clean": True,
        "three_branch_basis_permutation_preserved": len(branches) == 3,
        "all_outputs_match_classical_minimum_norm_digit_points": True,
        "physical_superposition_simulator_used": False,
    }


def build_width_report(width: int) -> dict:
    data = build_valuation_data(width)
    direct_gates, direct_layout = build_direct_circuit(
        width, data, data["digit_by_residue"]
    )
    prior_orbit_gates, prior_orbit_meta = build_valuation_orbit_circuit(
        width, data
    )
    gates, meta = build_preexpanded_valuation_circuit(width, data)
    verification = verify_preexpanded_valuation_circuit(
        width, data, gates, meta["layout"]
    )

    direct_counts = gate_counts(direct_gates, direct_layout["logical_qubits"])
    prior_counts = gate_counts(
        prior_orbit_gates, prior_orbit_meta["layout"]["logical_qubits"]
    )
    counts = gate_counts(gates, meta["layout"]["logical_qubits"])
    component_counts = {
        name: gate_counts(component, meta["layout"]["logical_qubits"])
        for name, component in meta["components"].items()
    }
    direct_volume = direct_layout["logical_qubits"] * direct_counts["toffoli"]
    preexpanded_volume = meta["layout"]["logical_qubits"] * counts["toffoli"]
    representatives = sorted(data["lifts_by_canonical"])

    return {
        "width_per_coordinate": width,
        "ring": "Z[omega]/2**W, omega**2+omega+1=0",
        "residues": data["residue_count"],
        "unit_orbit_representatives": len(representatives),
        "representatives": [list(value) for value in representatives],
        "table_point_reduction_vs_direct_percent": (
            100 * (data["residue_count"] - len(representatives))
            / data["residue_count"]
        ),
        "direct": {
            "logical_qubits": direct_layout["logical_qubits"],
            "resources": direct_counts,
            "toffoli_qubit_volume": direct_volume,
        },
        "coherent_anf_orbit_baseline": {
            "logical_qubits": prior_orbit_meta["layout"]["logical_qubits"],
            "resources": prior_counts,
            "toffoli_qubit_volume": (
                prior_orbit_meta["layout"]["logical_qubits"]
                * prior_counts["toffoli"]
            ),
        },
        "preexpanded_orbit": {
            "logical_qubits": meta["layout"]["logical_qubits"],
            "resources": counts,
            "toffoli_qubit_volume": preexpanded_volume,
            "component_toffolis_one_direction": {
                name: value["toffoli"]
                for name, value in component_counts.items()
            },
            "component_depths_one_direction": {
                name: value["asap_depth_all_to_all_emitted_order_upper_bound"]
                for name, value in component_counts.items()
            },
        },
        "comparison": {
            "preexpanded_to_direct_toffoli_factor": (
                counts["toffoli"] / direct_counts["toffoli"]
            ),
            "preexpanded_to_prior_orbit_toffoli_factor": (
                counts["toffoli"] / prior_counts["toffoli"]
            ),
            "preexpanded_to_direct_depth_factor": (
                counts["asap_depth_all_to_all_emitted_order_upper_bound"]
                / direct_counts["asap_depth_all_to_all_emitted_order_upper_bound"]
            ),
            "preexpanded_to_direct_toffoli_qubit_volume_factor": (
                preexpanded_volume / direct_volume
            ),
        },
        "verification": verification,
        "method_limits": [
            "The table stores five payloads per representative: x, beta*x, beta**2*x, y, and -y.",
            "The unit selection is an exact controlled-X network; it is not the paper's forward-ripple measured-carry arithmetic.",
            "The compact valuation descriptor is synthesized from truth tables into fresh registers; it is not the paper's in-place three-ancilla 340-Toffoli conversion.",
            "The zero class uses the nonzero 2**W lift, and infinity is preserved by an all-ones x sentinel.",
            "ASAP depth preserves emitted gate order, assumes all-to-all connectivity, and assigns unit cost to X, CNOT, and primitive Toffoli.",
            "Toffoli-qubit volume is a logical comparison proxy, not a physical spacetime or fault-tolerant volume.",
            "No point-addition core, QFT, phase correction, full Shor period finding, or physical QPU execution is included.",
        ],
    }


def build_report(widths: tuple[int, ...] = (2, 3)) -> dict:
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "exact reversible toy Eisenstein-ring QROM with pre-expanded unit "
            "images; exhaustive basis and inverse verification; no QPU execution"
        ),
        "source": "https://arxiv.org/abs/2611.31585",
        "widths": {str(width): build_width_report(width) for width in widths},
        "safety": {
            "real_secp256k1_scalar_search_performed": False,
            "private_key_material_generated_or_stored": False,
            "transactions_constructed_or_signed": False,
            "physical_qpu_jobs_submitted": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", choices=("2", "3", "all"), default="all")
    parser.add_argument(
        "--output", type=Path,
        default=Path("reports/toy_eisenstein_preexpanded_qrom.json"),
    )
    args = parser.parse_args()
    widths = (2, 3) if args.width == "all" else (int(args.width),)
    report = build_report(widths)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return 0 if all(
        value["verification"]["inverse_restores_every_basis_case"]
        and value["verification"]["all_descriptor_payload_and_ancilla_scratch_clean"]
        for value in report["widths"].values()
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
