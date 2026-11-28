import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from scripts.toy_six_unit_orbit_qrom import (
    ANCILLAS,
    BETA,
    CODE_MAP,
    CURVE_B,
    DESCRIPTOR,
    DIRECT_ANCILLAS,
    DIRECT_OUTPUT,
    FIELD_P,
    GENERATOR,
    GROUP_ORDER,
    INPUT,
    LAMBDA,
    ORBIT_DATA,
    OUTPUT_POINT,
    PERMUTATION,
    REP,
    TEMP_POINT,
    append_decoder_gates,
    asap_schedule,
    apply_circuit,
    build_direct_circuit,
    build_orbit_circuit,
    build_report,
    decoder_value,
    encode_point,
    point_table,
    register_value,
    scalar_mul,
    synthesize_permutation,
)


class ToySixUnitOrbitQROMTests(unittest.TestCase):
    def test_toy_curve_and_six_unit_eigenvalue_identity(self):
        self.assertEqual(GROUP_ORDER, 13)
        self.assertEqual(FIELD_P, 7)
        self.assertEqual(BETA, 4)
        self.assertEqual(LAMBDA, 9)
        self.assertEqual(pow(BETA, 3, FIELD_P), 1)
        self.assertEqual((LAMBDA**2 + LAMBDA + 1) % GROUP_ORDER, 0)

    def test_orbits_partition_toy_group(self):
        self.assertEqual(
            ORBIT_DATA,
            [(0, [0]), (1, [1, 3, 4, 9, 10, 12]), (2, [2, 5, 6, 7, 8, 11])],
        )
        members = [member for _, orbit in ORBIT_DATA for member in orbit]
        self.assertEqual(sorted(members), list(range(GROUP_ORDER)))
        self.assertEqual(len(set(members)), GROUP_ORDER)

    def test_orbit_code_is_a_permutation_on_all_four_bit_states(self):
        self.assertEqual(sorted(PERMUTATION), list(range(16)))
        self.assertEqual(sorted(CODE_MAP.values()), list(range(GROUP_ORDER)))
        gates = synthesize_permutation(PERMUTATION, 4, [8, 9, 10])
        for scalar in range(16):
            with self.subTest(scalar=scalar):
                self.assertEqual(apply_circuit(scalar, gates), PERMUTATION[scalar])

    def test_descriptor_and_curve_unit_reconstruct_every_toy_point(self):
        rep_codes = {0: 0, 1: 1, 3: 2}
        for scalar in range(GROUP_ORDER):
            code = CODE_MAP[scalar]
            rep_lo, rep_hi, j_lo, j_hi, sign = decoder_value(code)
            rep_code = rep_lo | (rep_hi << 1)
            representative = rep_codes[rep_code]
            j = j_lo | (j_hi << 1)
            rep_point = scalar_mul(representative, GENERATOR, FIELD_P, CURVE_B)
            if rep_point is None:
                transformed = None
            else:
                x, y = rep_point
                transformed = (
                    pow(BETA, j, FIELD_P) * x % FIELD_P,
                    y if sign == 0 else (-y) % FIELD_P,
                )
            self.assertEqual(
                transformed,
                scalar_mul(scalar, GENERATOR, FIELD_P, CURVE_B),
            )

    def test_decoder_cleans_and_returns_expected_descriptor(self):
        gates = append_decoder_gates()
        for code in range(16):
            state = apply_circuit(code, gates)
            actual = tuple((state >> wire) & 1 for wire in DESCRIPTOR)
            self.assertEqual(actual, decoder_value(code))

    def test_direct_and_orbit_circuits_match_all_basis_inputs(self):
        direct = build_direct_circuit()
        orbit, layout = build_orbit_circuit()
        scratch = DESCRIPTOR + TEMP_POINT + ANCILLAS
        table = point_table()
        for scalar in range(16):
            expected = table[scalar] if scalar < GROUP_ORDER else 0
            with self.subTest(scalar=scalar):
                direct_initial = scalar
                direct_result = apply_circuit(direct_initial, direct)
                self.assertEqual(register_value(direct_result, INPUT), scalar)
                self.assertEqual(register_value(direct_result, DIRECT_OUTPUT), expected)
                self.assertEqual(register_value(direct_result, DIRECT_ANCILLAS), 0)

                orbit_initial = scalar
                orbit_result = apply_circuit(orbit_initial, orbit)
                self.assertEqual(register_value(orbit_result, INPUT), scalar)
                self.assertEqual(register_value(orbit_result, OUTPUT_POINT), expected)
                self.assertEqual(register_value(orbit_result, scratch), 0)

    def test_nonzero_xor_targets_and_inverse_uncomputation(self):
        direct = build_direct_circuit()
        orbit, _ = build_orbit_circuit()
        table = point_table()
        for scalar in range(16):
            expected = table[scalar] if scalar < GROUP_ORDER else 0
            prior = ((scalar * 7) ^ 0x2B) & 0x3F
            with self.subTest(scalar=scalar):
                direct_initial = scalar | (prior << 4)
                direct_result = apply_circuit(direct_initial, direct)
                self.assertEqual(register_value(direct_result, DIRECT_OUTPUT),
                                 prior ^ expected)
                self.assertEqual(apply_circuit(direct_result, list(reversed(direct))),
                                 direct_initial)

                orbit_initial = scalar | (prior << 15)
                orbit_result = apply_circuit(orbit_initial, orbit)
                self.assertEqual(register_value(orbit_result, OUTPUT_POINT),
                                 prior ^ expected)
                self.assertEqual(apply_circuit(orbit_result, list(reversed(orbit))),
                                 orbit_initial)

    def test_asap_schedule_is_valid_and_rejects_invalid_wires(self):
        gates = [
            ("x", 0),
            ("x", 1),
            ("cnot", 0, 2),
            ("toffoli", 1, 2, 3),
        ]
        layers = asap_schedule(gates, 4)
        self.assertEqual(layers, [1, 1, 2, 3])

        occupied = {}
        for gate, layer in zip(gates, layers):
            wires = set(gate[1:])
            used = occupied.setdefault(layer, set())
            self.assertFalse(used.intersection(wires))
            used.update(wires)

        with self.assertRaises(ValueError):
            asap_schedule([("x", 4)], 4)
        with self.assertRaises(ValueError):
            asap_schedule([("cnot", 1, 1)], 4)
        with self.assertRaises(ValueError):
            asap_schedule([("not-a-gate", 0)], 4)

    def test_depth_metrics_are_explicitly_emitted_order_estimates(self):
        report = build_report()
        for name in ("direct", "orbit_compressed"):
            gates = report["circuits"][name]["gates"]
            depth = gates["asap_depth_all_to_all_emitted_order_upper_bound"]
            self.assertGreater(depth, 0)
            self.assertLessEqual(depth, gates["total_listed_gates"])
            self.assertFalse(gates["depth_is_optimized_or_hardware_measured"])
            self.assertGreaterEqual(gates["maximum_parallel_gates_in_one_layer"], 1)
            self.assertIn("all-to-all connectivity", gates["depth_model"])

        self.assertGreater(
            report["comparison"]["orbit_to_direct_asap_depth_factor"], 0
        )
        self.assertEqual(
            set(report["circuits"]["orbit_compressed"]["component_asap_depths_one_direction"]),
            {
                "canonicalization_one_direction",
                "descriptor_decode_one_direction",
                "representative_lookup_one_direction",
                "controlled_curve_unit_transform",
            },
        )

    def test_exact_resource_counts_and_table_tradeoff(self):
        report = build_report()
        direct = report["circuits"]["direct"]
        orbit = report["circuits"]["orbit_compressed"]
        self.assertEqual(direct["gates"]["toffoli"], 91)
        self.assertEqual(orbit["gates"]["toffoli"], 298)
        self.assertEqual(direct["logical_qubits"], 12)
        self.assertEqual(orbit["logical_qubits"], 24)
        self.assertEqual(report["orbit_table"]["direct_scalar_table_points"], 13)
        self.assertEqual(report["orbit_table"]["unit_orbit_representative_points"], 3)
        self.assertAlmostEqual(
            report["comparison"]["table_point_reduction_percent"],
            100 * 10 / 13,
        )
        self.assertGreater(report["comparison"]["orbit_to_direct_toffoli_factor"], 3.2)
        self.assertFalse(report["circuits"]["orbit_compressed"]["gates"]["t_count_is_compiled_or_measured"])

    def test_sparse_two_branch_superposition_and_safety_labels(self):
        report = build_report()
        self.assertTrue(report["verification"]["two_branch_superposition_preserved"])
        self.assertTrue(report["verification"]["all_scratch_and_ancillas_clean"])
        self.assertFalse(report["safety"]["secp256k1_scalar_enumeration_performed"])
        self.assertFalse(report["safety"]["physical_qpu_jobs_submitted"])
        self.assertIn("not Shor period finding", " ".join(report["method_limits"]))

    def test_direct_script_execution_writes_report(self):
        root = Path(__file__).resolve().parents[1]
        script = root / "scripts" / "toy_six_unit_orbit_qrom.py"
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "orbit-qrom.json"
            completed = subprocess.run(
                [sys.executable, str(script), "--output", str(output)],
                cwd=root, capture_output=True, text=True, check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["circuits"]["direct"]["gates"]["toffoli"], 91)
            self.assertEqual(report["circuits"]["orbit_compressed"]["gates"]["toffoli"], 298)


if __name__ == "__main__":
    unittest.main()
