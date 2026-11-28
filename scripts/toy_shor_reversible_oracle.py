"""Synthesize an exact reversible modular-exponentiation oracle for F17*.

The circuit implements |a,b,z> -> |a,b,z*3^a*5^(-b) mod 17> for valid
nonzero output-register values. It is a toy Shor subroutine, not a full Shor
circuit, elliptic-curve circuit, QPU run, or Puzzle #71 oracle.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

MODULUS = 17
BASE = 3
TOY_LOGARITHM = 5
TARGET = pow(BASE, TOY_LOGARITHM, MODULUS)
ORDER = 16
Q = 256
A_WIRES = list(range(0, 8))
B_WIRES = list(range(8, 16))
OUTPUT_WIRES = list(range(16, 21))
ANCILLA_WIRES = [21, 22, 23]
TOTAL_QUBITS = 24


def x_gate(target: int) -> tuple:
    return ("x", target)


def cnot_gate(control: int, target: int) -> tuple:
    return ("cnot", control, target)


def toffoli_gate(first: int, second: int, target: int) -> tuple:
    return ("toffoli", first, second, target)


def append_mcx(gates: list[tuple], controls: list[int], target: int,
               ancillas: list[int]) -> None:
    """Exact positive MCX using a clean Toffoli chain and uncomputation."""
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
    chain = ancillas[:needed]
    if len(chain) < needed:
        raise ValueError(f"{count}-control X needs {needed} clean ancillas")
    gates.append(toffoli_gate(controls[0], controls[1], chain[0]))
    for index in range(2, count - 1):
        gates.append(toffoli_gate(chain[index - 2], controls[index], chain[index - 1]))
    gates.append(toffoli_gate(chain[-1], controls[-1], target))
    for index in range(count - 2, 1, -1):
        gates.append(toffoli_gate(chain[index - 2], controls[index], chain[index - 1]))
    gates.append(toffoli_gate(controls[0], controls[1], chain[0]))


def append_mcx_pattern(gates: list[tuple], controls: list[int], values: list[int],
                       target: int, ancillas: list[int]) -> None:
    negative = [wire for wire, value in zip(controls, values) if value == 0]
    gates.extend(x_gate(wire) for wire in negative)
    append_mcx(gates, controls, target, ancillas)
    gates.extend(x_gate(wire) for wire in reversed(negative))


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
    # Forward along the path and backward without the last edge swaps only endpoints.
    for first, second in edges + list(reversed(edges[:-1])):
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


def controlled_multiplier_permutation(constant: int) -> list[int]:
    """Six-bit permutation: control=1 multiplies valid F17* data by constant."""
    if not 1 <= constant < MODULUS or math.gcd(constant, MODULUS) != 1:
        raise ValueError("constant must be a nonzero field element")
    permutation = []
    for state in range(1 << 6):
        control = state & 1
        data = state >> 1
        if control and 1 <= data < MODULUS:
            data = constant * data % MODULUS
        # 0 and 17..31 are invalid output encodings; leave them fixed.
        permutation.append(control | (data << 1))
    if sorted(permutation) != list(range(1 << 6)):
        raise AssertionError("controlled multiplier extension is not bijective")
    return permutation


def local_to_global_gate(gate: tuple, mapping: list[int]) -> tuple:
    return (gate[0],) + tuple(mapping[wire] for wire in gate[1:])


def multiplier_constants() -> list[dict]:
    inverse_target = pow(TARGET, -1, MODULUS)
    result = []
    for index in range(4):
        result.append({"register": "a", "bit": index,
                       "constant": pow(BASE, 1 << index, MODULUS)})
    for index in range(4):
        result.append({"register": "b", "bit": index,
                       "constant": pow(inverse_target, 1 << index, MODULUS)})
    return result


def build_oracle() -> tuple[list[tuple], list[dict]]:
    gates = []
    components = []
    for item in multiplier_constants():
        control = A_WIRES[item["bit"]] if item["register"] == "a" else B_WIRES[item["bit"]]
        local_permutation = controlled_multiplier_permutation(item["constant"])
        local_gates = synthesize_permutation(local_permutation, 6, [6, 7, 8])
        mapping = [control] + OUTPUT_WIRES + ANCILLA_WIRES
        global_gates = [local_to_global_gate(gate, mapping) for gate in local_gates]
        gates.extend(global_gates)
        counts = Counter(gate[0] for gate in global_gates)
        components.append({
            **item,
            "six_bit_permutation_states": len(local_permutation),
            "gate_counts": {name: counts.get(name, 0) for name in ("x", "cnot", "toffoli")},
            "total_gates": len(global_gates),
        })
    return gates, components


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
    return sum(((state >> wire) & 1) << bit for bit, wire in enumerate(wires))


def oracle_value(a: int, b: int, output: int = 1) -> int:
    factor = pow(BASE, a, MODULUS) * pow(pow(TARGET, b, MODULUS), -1, MODULUS) % MODULUS
    return output * factor % MODULUS


def asap_depth(gates: list[tuple], qubit_count: int) -> int:
    """Greedy earliest-start depth preserving gate order and all-to-all access."""
    last_layer = [0] * qubit_count
    for gate in gates:
        wires = gate[1:]
        layer = 1 + max(last_layer[wire] for wire in wires)
        for wire in wires:
            last_layer[wire] = layer
    return max(last_layer, default=0)


def build_report() -> dict:
    gates, components = build_oracle()
    counts = Counter(gate[0] for gate in gates)
    basis_cases = 0
    inverse_cases = 0
    all_inputs_preserved = True
    all_ancillas_clean = True
    all_outputs_correct = True
    all_inverses_restore = True

    # The order is 16, so four low bits in each exponent register cover every
    # distinct function value; the upper four exponent bits are identity controls.
    for a in range(ORDER):
        for b in range(ORDER):
            initial = a | (b << 8) | (1 << OUTPUT_WIRES[0])
            transformed = apply_circuit(initial, gates)
            basis_cases += 1
            all_inputs_preserved &= register_value(transformed, A_WIRES + B_WIRES) == (a | (b << 8))
            all_ancillas_clean &= register_value(transformed, ANCILLA_WIRES) == 0
            all_outputs_correct &= register_value(transformed, OUTPUT_WIRES) == oracle_value(a, b)
            restored = apply_circuit(transformed, list(reversed(gates)))
            inverse_cases += 1
            all_inverses_restore &= restored == initial

    # A non-|1> valid output basis state verifies in-place multiplication, not XOR lookup.
    arbitrary_a, arbitrary_b, arbitrary_output = 11, 6, 2
    arbitrary_initial = arbitrary_a | (arbitrary_b << 8) | (arbitrary_output << 16)
    arbitrary_result = apply_circuit(arbitrary_initial, gates)
    arbitrary_output_correct = register_value(arbitrary_result, OUTPUT_WIRES) == oracle_value(
        arbitrary_a, arbitrary_b, arbitrary_output
    )
    arbitrary_ancilla_clean = register_value(arbitrary_result, ANCILLA_WIRES) == 0

    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "exact reversible toy modular-exponentiation circuit over F17*; not a full Shor circuit or physical QPU result",
        "problem": {
            "group": "multiplicative subgroup of F_17^*",
            "modulus": MODULUS,
            "base": BASE,
            "public_target": TARGET,
            "known_toy_logarithm_for_validation": TOY_LOGARITHM,
            "base_order": ORDER,
            "oracle": "|a,b,z> -> |a,b,z * 3^a * 5^(-b) mod 17>",
        },
        "registers": {
            "a_exponent_bits": 8,
            "b_exponent_bits": 8,
            "output_bits": 5,
            "clean_ancilla_bits": 3,
            "total_logical_qubits": TOTAL_QUBITS,
            "output_initial_state_for_DLP_oracle": 1,
            "high_exponent_bits_are_noops_because_order_is_16": True,
        },
        "controlled_multipliers": components,
        "gate_counts": {
            "x": counts.get("x", 0),
            "cnot": counts.get("cnot", 0),
            "toffoli": counts.get("toffoli", 0),
            "total_listed_gates": len(gates),
            "naive_7t_per_toffoli_estimate": 7 * counts.get("toffoli", 0),
            "t_count_is_compiled_or_measured": False,
            "asap_depth_all_to_all_upper_bound": asap_depth(gates, TOTAL_QUBITS),
            "depth_model": (
                "greedy earliest-start schedule preserving emitted gate order; "
                "X, CNOT, and primitive Toffoli each count as one layer; "
                "all-to-all connectivity assumed; no gate reordering or routing"
            ),
            "depth_is_optimized_or_hardware_measured": False,
            "connectivity_routing_included": False,
        },
        "verification": {
            "distinct_exponent_pairs_checked": basis_cases,
            "inverse_uncomputation_cases_checked": inverse_cases,
            "all_outputs_match_classical_modular_exponentiation": all_outputs_correct,
            "all_exponent_registers_preserved": all_inputs_preserved,
            "all_clean_ancillas_restored": all_ancillas_clean,
            "inverse_restores_every_tested_basis_state": all_inverses_restore,
            "arbitrary_valid_output_register_tested": True,
            "arbitrary_output_multiplication_correct": arbitrary_output_correct,
            "arbitrary_case_ancillas_clean": arbitrary_ancilla_clean,
        },
        "limitations": [
            "This is only the reversible modular-exponentiation oracle for a toy multiplicative group; it does not include QFT gates, state preparation, measurement, or classical post-processing in one circuit.",
            "The target is a known toy group element in F17*, not an elliptic-curve public key or Bitcoin secret.",
            "The 24-qubit count includes three clean ancillas used to decompose five-control X gates; the 21 state-register qubits are the two exponent registers and five-bit output register.",
            "Toffoli is retained as a primitive gate. The 7-T-per-Toffoli figure is a naive accounting estimate, not a compiled T count. The reported ASAP depth is a valid emitted-order schedule under all-to-all connectivity, not optimized, routed, or hardware depth; no noise or physical cost is modeled.",
            "The circuit is not a secp256k1 scalar-multiplication circuit, not a HASH160 oracle, and does not solve Puzzle #71.",
        ],
        "safety": {
            "real_cryptographic_private_key_or_candidate_scalar_search_performed": False,
            "real_private_key_material_generated_or_stored": False,
            "bitcoin_transactions_constructed_or_signed": False,
            "physical_qpu_jobs_submitted": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/toy_shor_reversible_oracle.json"))
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
