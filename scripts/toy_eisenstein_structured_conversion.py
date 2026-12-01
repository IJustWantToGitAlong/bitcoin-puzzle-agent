"""Small-width port of the paper's in-place Eisenstein descriptor conversion.

The circuit uses reversible ripple add/subtract, controlled negation, controlled
swaps, X-basis measurement of temporary AND/carry wires, and conditional CZ
feed-forward. The lane simulator represents an equal-amplitude superposition
of computational-basis inputs: every X measurement outcome is shared by all
lanes and a phase bitmask tracks relative phases.

This is an exact logical toy study, not a physical QPU experiment, full
secp256k1 point-addition circuit, or Puzzle #71 candidate search.
"""
from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timezone
from pathlib import Path

K0 = ("constant", 0)
K1 = ("constant", 1)
EXHAUSTIVE_WIDTHS = (2, 3)
RESOURCE_WIDTHS = tuple(range(2, 10))
PAPER_W9_TOFFOLI = 340


class LaneCircuit:
    """Bit-sliced branch simulator with one shared X-measurement result per operation."""

    def __init__(self, lanes: int, seed: int = 0, force_outcome: int | None = None):
        if lanes < 1:
            raise ValueError("lanes must be positive")
        if force_outcome not in (None, 0, 1):
            raise ValueError("force_outcome must be None, 0, or 1")
        self.lanes = lanes
        self.all_lanes = (1 << lanes) - 1
        self.rng = random.Random(seed)
        self.force_outcome = force_outcome
        self.wires: dict[int, int] = {}
        self.next_wire = 0
        self.live = 0
        self.peak_live = 0
        self.toffoli = 0
        self.cnot = 0
        self.x_count = 0
        self.measurements = 0
        self.phase_mask = 0
        self.freed_nonzero = 0
        self.measurement_record: list[int] = []

    def alloc(self, count: int) -> list[int]:
        result = []
        for _ in range(count):
            wire = self.next_wire
            self.next_wire += 1
            self.wires[wire] = 0
            self.live += 1
            self.peak_live = max(self.peak_live, self.live)
            result.append(wire)
        return result

    def free(self, wires: list[int]) -> None:
        for wire in wires:
            value = self.wires.pop(wire)
            if value:
                self.freed_nonzero += 1
            self.live -= 1

    def load(self, values: list[int], width: int) -> list[int]:
        if len(values) != self.lanes:
            raise ValueError("one basis value is required per lane")
        wires = self.alloc(width)
        for lane, value in enumerate(values):
            for bit, wire in enumerate(wires):
                if (value >> bit) & 1:
                    self.wires[wire] |= 1 << lane
        return wires

    def read(self, wires: list[int]) -> list[int]:
        values = [0] * self.lanes
        for bit, wire in enumerate(wires):
            mask = self.wires[wire]
            while mask:
                low = mask & -mask
                lane = low.bit_length() - 1
                values[lane] |= 1 << bit
                mask ^= low
        return values

    def x(self, wire: int, condition: int | None = None) -> None:
        self.x_count += 1
        self.wires[wire] ^= self.all_lanes if condition is None else condition

    def cx(self, control: int, target: int, condition: int | None = None) -> None:
        self.cnot += 1
        mask = self.all_lanes if condition is None else condition
        self.wires[target] ^= self.wires[control] & mask

    def ccx(self, first: int, second: int, target: int,
            condition: int | None = None) -> None:
        self.toffoli += 1
        mask = self.all_lanes if condition is None else condition
        self.wires[target] ^= self.wires[first] & self.wires[second] & mask

    def and_(self, first: int, second: int) -> int:
        target = self.alloc(1)[0]
        self.toffoli += 1
        self.wires[target] = self.wires[first] & self.wires[second]
        return target

    def cz(self, first: int, second: int, condition: int | None = None) -> None:
        mask = self.all_lanes if condition is None else condition
        self.phase_mask ^= self.wires[first] & self.wires[second] & mask

    def measure_x(self, wire: int, condition: int | None = None) -> int:
        """Measure one temporary Boolean wire in X and retain its phase byproduct."""
        self.measurements += 1
        outcome = (
            self.force_outcome
            if self.force_outcome is not None
            else self.rng.getrandbits(1)
        )
        self.measurement_record.append(outcome)
        outcome_mask = self.all_lanes if outcome else 0
        if condition is not None:
            outcome_mask &= condition
        if condition is None:
            self.phase_mask ^= outcome_mask & self.wires.pop(wire)
            self.live -= 1
        else:
            self.phase_mask ^= outcome_mask & self.wires[wire]
            self.wires[wire] &= ~condition
        return outcome_mask


def _is_constant(value) -> bool:
    return value is K0 or value is K1


def _constant_bits(value: int, width: int) -> list:
    return [K1 if (value >> bit) & 1 else K0 for bit in range(width)]


def _materialize_operand(circuit: LaneCircuit, operand):
    if isinstance(operand, tuple) and operand[0] == "and":
        temporary = circuit.and_(operand[1], operand[2])

        def uncompute() -> None:
            outcome = circuit.measure_x(temporary)
            circuit.cz(operand[1], operand[2], condition=outcome)

        return temporary, uncompute
    return operand, None


def _majority(circuit: LaneCircuit, x, y: int, carry_in: int | None):
    x, cleanup = _materialize_operand(circuit, x)
    if carry_in is None:
        if x is K0:
            temporary = None
        elif x is K1:
            temporary = circuit.alloc(1)[0]
            circuit.cx(y, temporary)
        else:
            temporary = circuit.and_(x, y)
    elif x is K0:
        temporary = circuit.and_(y, carry_in)
    elif x is K1:
        circuit.x(y)
        circuit.x(carry_in)
        temporary = circuit.and_(y, carry_in)
        circuit.x(y)
        circuit.x(carry_in)
        circuit.x(temporary)
    else:
        circuit.cx(carry_in, x)
        circuit.cx(carry_in, y)
        temporary = circuit.and_(x, y)
        circuit.cx(carry_in, temporary)
        circuit.cx(carry_in, x)
        circuit.cx(carry_in, y)
    if cleanup:
        cleanup()
    return temporary


def _unmajority(circuit: LaneCircuit, x, y: int, carry_in: int | None,
                temporary: int | None) -> None:
    if temporary is None:
        return
    if carry_in is None:
        if x is K1:
            circuit.cx(y, temporary)
            circuit.free([temporary])
        else:
            outcome = circuit.measure_x(temporary)
            circuit.cz(x, y, condition=outcome)
    elif x is K0:
        outcome = circuit.measure_x(temporary)
        circuit.cz(y, carry_in, condition=outcome)
    elif x is K1:
        circuit.x(temporary)
        outcome = circuit.measure_x(temporary)
        circuit.x(y)
        circuit.x(carry_in)
        circuit.cz(y, carry_in, condition=outcome)
        circuit.x(y)
        circuit.x(carry_in)
    else:
        circuit.cx(carry_in, temporary)
        outcome = circuit.measure_x(temporary)
        circuit.cx(carry_in, x)
        circuit.cx(carry_in, y)
        circuit.cz(x, y, condition=outcome)
        circuit.cx(carry_in, x)
        circuit.cx(carry_in, y)


def _sum_bit(circuit: LaneCircuit, x, y: int, carry_in: int | None) -> None:
    if carry_in is not None:
        circuit.cx(carry_in, y)
    if x is K1:
        circuit.x(y)
    elif x is not K0:
        circuit.cx(x, y)


def _add(circuit: LaneCircuit, operand, target: list[int]) -> None:
    """Ripple-add operand into target modulo 2**len(target), erasing carries by X measurement."""
    width = len(target)
    padded = list(operand) + [K0] * (width - len(operand))
    carries = []
    carry = None
    for bit in range(width - 1):
        carry = _majority(circuit, padded[bit], target[bit], carry)
        carries.append(carry)
    for bit in reversed(range(width)):
        carry_in = carries[bit - 1] if bit else None
        x, cleanup = _materialize_operand(circuit, padded[bit])
        if bit < len(carries):
            _unmajority(circuit, x, target[bit], carry_in, carries[bit])
        _sum_bit(circuit, x, target[bit], carry_in)
        if cleanup:
            cleanup()


def _subtract(circuit: LaneCircuit, operand, target: list[int]) -> None:
    for wire in target:
        circuit.x(wire)
    _add(circuit, operand, target)
    for wire in target:
        circuit.x(wire)


def _controlled_swap(circuit: LaneCircuit, control: int,
                     first: list[int], second: list[int]) -> None:
    """Fredkin decomposition: two CNOTs and one Toffoli per bit."""
    for a, b in zip(first, second):
        circuit.cx(b, a)
        circuit.ccx(control, a, b)
        circuit.cx(b, a)


def _controlled_add(circuit: LaneCircuit, control: int,
                    operand: list[int], target: list[int]) -> None:
    _add(circuit, [("and", control, wire) for wire in operand], target)


def _controlled_subtract(circuit: LaneCircuit, control: int,
                         operand: list[int], target: list[int]) -> None:
    _subtract(circuit, [("and", control, wire) for wire in operand], target)


def _controlled_negate(circuit: LaneCircuit, control: int,
                       register: list[int]) -> None:
    """Two's-complement negation modulo 2**W, controlled by one bit."""
    for wire in register:
        circuit.cx(control, wire)
    _add(circuit, [control], register)


def _and_measure_uncompute(circuit: LaneCircuit, first: int, second: int,
                           negate_second: bool = False):
    if negate_second:
        circuit.x(second)
    temporary = circuit.and_(first, second)
    if negate_second:
        circuit.x(second)

    def uncompute() -> None:
        outcome = circuit.measure_x(temporary)
        if negate_second:
            circuit.x(second)
        circuit.cz(first, second, condition=outcome)
        if negate_second:
            circuit.x(second)

    return temporary, uncompute


def _wrap_negated_uncompute(circuit: LaneCircuit, uncompute, wires) -> None:
    first, second = wires
    circuit.x(first)
    circuit.x(second)
    uncompute()
    circuit.x(first)
    circuit.x(second)


def _extract_unit_bits(circuit: LaneCircuit, xa: list[int], xb: list[int],
                       j0: int, j1: int, width: int) -> None:
    """Set j0=[j=1], j1=[j=2] at the first nonzero 2-adic coordinate pair."""
    cleanup_stack = []
    zero_prefix = None
    for bit in range(width):
        a, b = xa[bit], xb[bit]
        unit_one, undo_one = _and_measure_uncompute(circuit, b, a, negate_second=True)
        unit_two, undo_two = _and_measure_uncompute(circuit, a, b)
        cleanup_stack.extend((undo_one, undo_two))
        if zero_prefix is None:
            circuit.cx(unit_one, j0)
            circuit.cx(unit_two, j1)
        else:
            circuit.ccx(zero_prefix, unit_one, j0)
            circuit.ccx(zero_prefix, unit_two, j1)
        if bit < width - 1:
            circuit.x(a)
            circuit.x(b)
            next_zero, undo_zero = _and_measure_uncompute(circuit, a, b)
            circuit.x(a)
            circuit.x(b)
            cleanup_stack.append(
                lambda undo_zero=undo_zero, a=a, b=b:
                    _wrap_negated_uncompute(circuit, undo_zero, (a, b))
            )
            if zero_prefix is None:
                zero_prefix = next_zero
            else:
                combined, undo_combined = _and_measure_uncompute(
                    circuit, zero_prefix, next_zero
                )
                cleanup_stack.append(undo_combined)
                zero_prefix = combined
    for cleanup in reversed(cleanup_stack):
        cleanup()


def _extract_sign_bit(circuit: LaneCircuit, xa: list[int],
                      sign: int, width: int) -> None:
    """XOR the bit immediately above the lowest set bit of xa into sign."""
    cleanup_stack = []
    zero_prefix = None
    for bit in range(width - 1):
        adjacent, undo_adjacent = _and_measure_uncompute(
            circuit, xa[bit], xa[bit + 1]
        )
        cleanup_stack.append(undo_adjacent)
        if zero_prefix is None:
            circuit.cx(adjacent, sign)
        else:
            circuit.ccx(zero_prefix, adjacent, sign)
        if bit < width - 2:
            if zero_prefix is None:
                prefix = circuit.alloc(1)[0]
                circuit.cx(xa[0], prefix)
                circuit.x(prefix)

                def undo_prefix(prefix=prefix) -> None:
                    circuit.x(prefix)
                    circuit.cx(xa[0], prefix)
                    circuit.free([prefix])

                cleanup_stack.append(undo_prefix)
                zero_prefix = prefix
            else:
                next_prefix, undo_prefix = _and_measure_uncompute(
                    circuit, zero_prefix, xa[bit], negate_second=True
                )
                cleanup_stack.append(undo_prefix)
                zero_prefix = next_prefix
    for cleanup in reversed(cleanup_stack):
        cleanup()


def conversion_forward(circuit: LaneCircuit, xa: list[int], xb: list[int],
                       width: int) -> tuple[int, int, int]:
    """In place: (a,b) -> (x'', sign, j0, j1), where j=j0+2*j1."""
    sign, j0, j1 = circuit.alloc(3)
    _extract_unit_bits(circuit, xa, xb, j0, j1, width)

    # x' = omega**(-j) x:
    # j=1: (a,b)->(b-a,-a); j=2: (a,b)->(-b,a-b).
    _controlled_subtract(circuit, j0, xa, xb)
    _controlled_swap(circuit, j0, xa, xb)
    _controlled_negate(circuit, j0, xb)
    _controlled_subtract(circuit, j1, xb, xa)
    _controlled_swap(circuit, j1, xa, xb)
    _controlled_negate(circuit, j1, xa)

    _extract_sign_bit(circuit, xa, sign, width)
    _controlled_negate(circuit, sign, xa)
    _controlled_negate(circuit, sign, xb)
    return sign, j0, j1


def conversion_inverse(circuit: LaneCircuit, xa: list[int], xb: list[int],
                       sign: int, j0: int, j1: int, width: int) -> None:
    """Reverse conversion_forward and erase its three descriptor bits."""
    _controlled_negate(circuit, sign, xb)
    _controlled_negate(circuit, sign, xa)
    _extract_sign_bit(circuit, xa, sign, width)
    _controlled_negate(circuit, j1, xa)
    _controlled_swap(circuit, j1, xa, xb)
    _controlled_add(circuit, j1, xb, xa)
    _controlled_negate(circuit, j0, xb)
    _controlled_swap(circuit, j0, xa, xb)
    _controlled_add(circuit, j0, xa, xb)
    _extract_unit_bits(circuit, xa, xb, j0, j1, width)
    circuit.free([sign, j0, j1])


def _valuation(value: int, width: int) -> int:
    if value == 0:
        return width
    return min((value & -value).bit_length() - 1, width)


def _omega_multiply(residue: tuple[int, int], modulus: int) -> tuple[int, int]:
    a, b = residue
    return (-b % modulus, (a - b) % modulus)


def reference_descriptor(residue: tuple[int, int], width: int) -> tuple[int, int, int, int]:
    """Mathematical reference map from the paper's valuation/bit-pair definition."""
    modulus = 1 << width
    a, b = residue[0] % modulus, residue[1] % modulus
    if a == 0 and b == 0:
        return 0, 0, 0, 0
    valuation = min(_valuation(a, width), _valuation(b, width))
    pair = ((a >> valuation) & 1, (b >> valuation) & 1)
    unit_power = {(1, 0): 0, (0, 1): 1, (1, 1): 2}.get(pair)
    if unit_power is None:
        raise AssertionError("nonzero residue has an invalid valuation bit pair")
    rotated = (a, b)
    for _ in range((-unit_power) % 3):
        rotated = _omega_multiply(rotated, modulus)
    sign = (rotated[0] >> (valuation + 1)) & 1 if valuation + 1 < width else 0
    if sign:
        rotated = (-rotated[0] % modulus, -rotated[1] % modulus)
    return rotated[0], rotated[1], sign, unit_power


def run_exhaustive_case(width: int, *, force_outcome: int | None = None,
                        seed: int = 0) -> dict:
    if width not in EXHAUSTIVE_WIDTHS:
        raise ValueError("exhaustive map verification supports widths 2 and 3")
    modulus = 1 << width
    values = list(range(1 << (2 * width)))
    circuit = LaneCircuit(len(values), seed=seed, force_outcome=force_outcome)
    xa = circuit.load([value & (modulus - 1) for value in values], width)
    xb = circuit.load([value >> width for value in values], width)
    initial_live = circuit.live

    sign, j0, j1 = conversion_forward(circuit, xa, xb, width)
    output_a = circuit.read(xa)
    output_b = circuit.read(xb)
    output_sign = circuit.read([sign])
    output_j0 = circuit.read([j0])
    output_j1 = circuit.read([j1])
    mapping_ok = True
    for value, a, b, s, first, second in zip(
        values, output_a, output_b, output_sign, output_j0, output_j1
    ):
        expected = reference_descriptor((value & (modulus - 1), value >> width), width)
        if (a, b, s, first, second) != (
            expected[0], expected[1], expected[2],
            int(expected[3] == 1), int(expected[3] == 2)
        ):
            mapping_ok = False
            break

    forward_phase_uniform = circuit.phase_mask in (0, circuit.all_lanes)
    forward_counts = {
        "toffoli": circuit.toffoli,
        "cnot": circuit.cnot,
        "x": circuit.x_count,
        "x_measurements": circuit.measurements,
        "peak_live_qubits": circuit.peak_live,
    }
    conversion_inverse(circuit, xa, xb, sign, j0, j1, width)
    restored_a = circuit.read(xa)
    restored_b = circuit.read(xb)
    inverse_ok = all(
        (a, b) == (value & (modulus - 1), value >> width)
        for value, a, b in zip(values, restored_a, restored_b)
    )
    inverse_phase_uniform = circuit.phase_mask in (0, circuit.all_lanes)
    clean = circuit.freed_nonzero == 0 and circuit.live == initial_live

    return {
        "width": width,
        "residues_checked": len(values),
        "measurement_mode": (
            "forced_zero" if force_outcome == 0
            else "forced_one" if force_outcome == 1
            else "seeded_common_outcomes"
        ),
        "seed": seed,
        "measurement_outcomes_recorded": circuit.measurements,
        "mapping_exact": mapping_ok,
        "forward_relative_phase_absent": forward_phase_uniform,
        "inverse_restores_input": inverse_ok,
        "inverse_relative_phase_absent": inverse_phase_uniform,
        "all_internal_ancillas_clean": clean,
        "freed_nonzero_qubits": circuit.freed_nonzero,
        "final_live_qubits": circuit.live,
        "forward_counts": forward_counts,
        "both_directions": {
            "toffoli": circuit.toffoli,
            "cnot": circuit.cnot,
            "x": circuit.x_count,
            "x_measurements": circuit.measurements,
            "standalone_peak_live_qubits": circuit.peak_live,
            "persistent_descriptor_qubits": 3,
            "temporary_workspace_peak": circuit.peak_live - (2 * width + 3),
        },
        "phase_mask": circuit.phase_mask,
        "phase_is_global": inverse_phase_uniform,
    }


def resource_count(width: int) -> dict:
    """Count the width-parametric circuit with one zero-valued lane; no exhaustive W>3 claim."""
    circuit = LaneCircuit(1, seed=0, force_outcome=0)
    xa = circuit.load([0], width)
    xb = circuit.load([0], width)
    sign, j0, j1 = conversion_forward(circuit, xa, xb, width)
    forward_toffoli = circuit.toffoli
    conversion_inverse(circuit, xa, xb, sign, j0, j1, width)
    input_restored = circuit.read(xa) == [0] and circuit.read(xb) == [0]
    phase_is_global = circuit.phase_mask in (0, circuit.all_lanes)
    return {
        "width": width,
        "residues_in_ring": str(1 << (2 * width)),
        "forward_toffoli": forward_toffoli,
        "inverse_toffoli": circuit.toffoli - forward_toffoli,
        "both_directions_toffoli": circuit.toffoli,
        "standalone_peak_live_qubits": circuit.peak_live,
        "persistent_descriptor_qubits": 3,
        "temporary_workspace_peak": circuit.peak_live - (2 * width + 3),
        "x_measurements_both_directions": circuit.measurements,
        "basis_validation": "zero-input round trip only; resource count is width-parametric",
        "input_restored": input_restored,
        "phase_is_global": phase_is_global,
        "clean_round_trip": (
            input_restored and phase_is_global
            and circuit.live == 2 * width and circuit.freed_nonzero == 0
        ),
    }


def build_report() -> dict:
    exhaustive = {}
    for width in EXHAUSTIVE_WIDTHS:
        cases = [
            run_exhaustive_case(width, force_outcome=0),
            run_exhaustive_case(width, force_outcome=1),
        ]
        cases.extend(
            run_exhaustive_case(width, force_outcome=None, seed=seed)
            for seed in range(8)
        )
        if not all(
            case["mapping_exact"]
            and case["forward_relative_phase_absent"]
            and case["inverse_restores_input"]
            and case["inverse_relative_phase_absent"]
            and case["all_internal_ancillas_clean"]
            for case in cases
        ):
            raise AssertionError(f"structured conversion failed at W={width}")
        counts = cases[0]["both_directions"]
        if any(case["both_directions"] != counts for case in cases[1:]):
            raise AssertionError("resource counts changed across measurement branches")
        exhaustive[str(width)] = {
            "residues_checked_per_branch": cases[0]["residues_checked"],
            "measurement_branches_checked": len(cases),
            "branch_modes": ["forced_zero", "forced_one"] + [
                f"seeded_common_outcomes:{seed}" for seed in range(8)
            ],
            "all_basis_maps_exact": True,
            "all_forward_and_inverse_phases_global": True,
            "all_inverse_round_trips_exact": True,
            "all_internal_ancillas_clean": True,
            "forward_toffoli": cases[0]["forward_counts"]["toffoli"],
            "both_directions": counts,
        }

    resource_frontier = [resource_count(width) for width in RESOURCE_WIDTHS]
    if resource_frontier[-1]["both_directions_toffoli"] != PAPER_W9_TOFFOLI:
        raise AssertionError("W=9 count no longer matches the paper's 340-Toffoli result")
    if not all(row["clean_round_trip"] for row in resource_frontier):
        raise AssertionError("resource-only round trip left input data, phase, or garbage")

    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": (
            "independent small-width port of the published in-place Eisenstein descriptor "
            "conversion; exact phase-aware toy checks and logical Toffoli counts; no QPU execution"
        ),
        "paper_reference": {
            "title": "How Small Can a Single Shor Run Be? Limits and Constructions for secp256k1",
            "arxiv": "https://arxiv.org/abs/2611.31585",
            "current_version_date": "2026-11-26",
            "appendix": "Appendix D, Unit-orbit digits",
            "reported_w9_both_directions_toffoli": PAPER_W9_TOFFOLI,
            "reported_persistent_descriptor_qubits": 3,
            "public_implementation": (
                "https://github.com/a85tract/secp256k1-shor-runs/blob/main/src/o1/hexwin_add.py"
            ),
        },
        "simulator": {
            "model": "bit-sliced phase-aware measurement-branch simulator",
            "lanes": (
                "one computational-basis component per lane; every X-basis measurement "
                "outcome is shared across all lanes, so phase masks test relative phase "
                "over an equal-amplitude input superposition"
            ),
            "feed_forward": "measurement outcome controls CZ phase corrections",
            "not_a_general_statevector_simulator": True,
        },
        "exhaustive_toy_verification": exhaustive,
        "resource_frontier": resource_frontier,
        "w9_toffoli_count_matches_paper": True,
        "interpretation": [
            "The W=9 340-Toffoli count includes the forward and inverse conversion together.",
            "The three persistent descriptor bits are sign, [j=1], and [j=2].",
            "Standalone peak qubits include temporary ripple/carry workspace; they are not an integrated point-addition-core peak estimate.",
            "W=2 and W=3 are exhaustively checked over every ring residue; W=4 through W=9 are width-parametric resource counts with a zero-input round trip, not exhaustive residue checks.",
        ],
        "limitations": [
            "No secp256k1 point-addition core, pair-based table-point arithmetic, digit phase oracle, semiclassical QFT, or complete Shor run is included.",
            "No physical QPU, noisy simulator, or fault-tolerant layout is used.",
            "No Bitcoin private-key or Puzzle #71 candidate-scalar search is performed.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/toy_eisenstein_structured_conversion.json"),
    )
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "exhaustive_widths": list(EXHAUSTIVE_WIDTHS),
        "w2_toffoli": report["resource_frontier"][0]["both_directions_toffoli"],
        "w3_toffoli": report["resource_frontier"][1]["both_directions_toffoli"],
        "w9_toffoli": report["resource_frontier"][-1]["both_directions_toffoli"],
        "w9_matches_paper": report["w9_toffoli_count_matches_paper"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
