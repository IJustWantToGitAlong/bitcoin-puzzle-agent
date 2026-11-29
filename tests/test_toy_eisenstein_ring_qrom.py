import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from scripts.toy_eisenstein_ring_qrom import (
    CURVES,
    build_report,
    build_ring_data,
    centered,
    eisenstein_norm,
    enumerate_ring_orbits,
    verify_curve_automorphisms,
    verify_digit_properties,
)


class ToyEisensteinRingQROMTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report()
        cls.width_reports = {
            int(width): value for width, value in cls.report["widths"].items()
        }

    def test_w2_and_w3_have_exact_six_unit_orbit_histograms(self):
        expected = {
            2: Counter({6: 2, 1: 1, 3: 1}),
            3: Counter({6: 10, 1: 1, 3: 1}),
        }
        for width in (2, 3):
            with self.subTest(width=width):
                orbits = enumerate_ring_orbits(width)
                self.assertEqual(Counter(len(members) for _, members in orbits),
                                 expected[width])
                members = [z for _, orbit in orbits for z in orbit]
                modulus = 1 << width
                self.assertEqual(len(members), modulus * modulus)
                self.assertEqual(len(set(members)), modulus * modulus)

    def test_reversible_residue_code_is_a_permutation(self):
        for width in (2, 3):
            with self.subTest(width=width):
                data = build_ring_data(width)
                codes = list(data["residue_to_code"].values())
                self.assertEqual(sorted(codes),
                                 list(range((1 << width) ** 2)))
                self.assertEqual(len(data["code_to_descriptor"]), len(codes))

    def test_all_nonzero_digits_are_minimum_norm_lifts(self):
        for width in (2, 3):
            with self.subTest(width=width):
                data = build_ring_data(width)
                result = verify_digit_properties(width, data)
                modulus = 1 << width
                self.assertEqual(
                    result["nonzero_minimum_norm_lifts_checked"],
                    modulus * modulus - 1,
                )
                for (a, b), digit in data["digit_by_residue"].items():
                    self.assertEqual((digit[0] - a) % modulus, 0)
                    self.assertEqual((digit[1] - b) % modulus, 0)
                    if (a, b) != (0, 0):
                        a0, b0 = centered(a, modulus), centered(b, modulus)
                        minimum = min(
                            eisenstein_norm((a0 + da * modulus,
                                             b0 + db * modulus))
                            for da in range(-2, 3)
                            for db in range(-2, 3)
                        )
                        self.assertEqual(eisenstein_norm(digit), minimum)

    def test_zero_class_uses_nonzero_modulus_digit(self):
        for width in (2, 3):
            with self.subTest(width=width):
                data = build_ring_data(width)
                self.assertEqual(data["digit_by_residue"][(0, 0)],
                                 (1 << width, 0))
                report = self.width_reports[width]
                self.assertTrue(
                    report["ring"]["lexicographic_digit_properties"]
                    ["zero_class_uses_nonzero_modulus_lift"]
                )

    def test_toy_curve_six_unit_automorphisms_match_scalar_action(self):
        for width in (2, 3):
            with self.subTest(width=width):
                result = verify_curve_automorphisms(width)
                self.assertTrue(result["all_six_units_match_group_action"])
                self.assertEqual(
                    result["six_unit_scalar_identities_checked"],
                    6 * CURVES[width]["group_order"],
                )

    def test_all_basis_inputs_inverse_and_nonzero_xor_targets_verified(self):
        for width in (2, 3):
            with self.subTest(width=width):
                result = self.width_reports[width]["verification"]["lexicographic"]
                residue_count = (1 << width) ** 2
                self.assertEqual(result["direct_basis_inputs_checked"],
                                 residue_count)
                self.assertEqual(result["orbit_basis_inputs_checked"],
                                 residue_count)
                self.assertTrue(result["inverse_restores_every_basis_case"])
                self.assertEqual(result["nonzero_xor_targets_checked"],
                                 residue_count)
                self.assertTrue(result["all_descriptor_and_point_scratch_clean"])
                self.assertTrue(result["all_outputs_match_minimum_norm_digit_points"])

    def test_unit_orbit_table_savings_do_not_imply_circuit_savings(self):
        expected = {
            2: {"representatives": 4, "direct_toffoli": 260,
                "orbit_toffoli": 692, "direct_qubits": 16,
                "orbit_qubits": 29},
            3: {"representatives": 12, "direct_toffoli": 3402,
                "orbit_toffoli": 15930, "direct_qubits": 27,
                "orbit_qubits": 48},
        }
        for width in (2, 3):
            with self.subTest(width=width):
                report = self.width_reports[width]
                ring = report["ring"]
                direct = report["circuits"]["direct_lexicographic_digits"]
                orbit = report["circuits"]["orbit_compressed_lexicographic"]
                self.assertEqual(ring["unit_orbit_table_points"],
                                 expected[width]["representatives"])
                self.assertEqual(direct["gates"]["toffoli"],
                                 expected[width]["direct_toffoli"])
                self.assertEqual(orbit["gates"]["toffoli"],
                                 expected[width]["orbit_toffoli"])
                self.assertEqual(direct["logical_qubits"],
                                 expected[width]["direct_qubits"])
                self.assertEqual(orbit["logical_qubits"],
                                 expected[width]["orbit_qubits"])
                self.assertGreater(orbit["gates"]["toffoli"],
                                   direct["gates"]["toffoli"])
                self.assertGreater(orbit["gates"]
                                   ["asap_depth_all_to_all_emitted_order_upper_bound"],
                                   direct["gates"]
                                   ["asap_depth_all_to_all_emitted_order_upper_bound"])

    def test_component_accounting_exposes_the_orbit_overhead(self):
        expected = {
            "canonicalization_one_direction",
            "descriptor_decode_one_direction",
            "representative_lookup_one_direction",
            "controlled_curve_unit_transform",
        }
        for width in (2, 3):
            with self.subTest(width=width):
                orbit = self.width_reports[width]["circuits"]["orbit_compressed_lexicographic"]
                self.assertEqual(set(orbit["component_gate_counts"]), expected)
                self.assertEqual(set(orbit["component_toffoli_counts"]), expected)
                self.assertEqual(set(orbit["component_asap_depths"]), expected)
                self.assertFalse(orbit["gates"]["depth_is_optimized_or_hardware_measured"])
                self.assertFalse(orbit["gates"]["t_count_is_compiled_or_measured"])

    def test_sparse_basis_branch_permutation_is_preserved(self):
        for width in (2, 3):
            with self.subTest(width=width):
                result = self.width_reports[width]["verification"]["lexicographic"]
                self.assertTrue(result["three_branch_basis_permutation_preserved"])
                self.assertFalse(result["physical_superposition_simulator_used"])

    def test_method_and_safety_limits_are_explicit(self):
        self.assertEqual(set(self.report["widths"]), {"2", "3"})
        for width in (2, 3):
            with self.subTest(width=width):
                section = self.width_reports[width]
                self.assertTrue(any("not a complete Shor run" in item
                                    for item in section["method_limits"]))
                self.assertTrue(any("valuation/bit-pair map follows" in item
                                    for item in section["method_limits"]))
                self.assertFalse(section["safety"]["real_secp256k1_scalar_search_performed"])
                self.assertFalse(section["safety"]["private_key_material_generated_or_stored"])
                self.assertFalse(section["safety"]["transactions_constructed_or_signed"])
                self.assertFalse(section["safety"]["physical_qpu_jobs_submitted"])



    def test_valuation_canonicalizer_selects_one_residue_per_unit_orbit(self):
        for width in (2, 3):
            with self.subTest(width=width):
                result = self.width_reports[width]["ring"]["valuation_digit_properties"]
                self.assertTrue(result["all_residues_reconstruct_from_canonical_and_unit"])
                self.assertTrue(result["every_unit_orbit_has_one_canonical_residue"])
                self.assertEqual(
                    result["unit_orbits_checked"],
                    len(enumerate_ring_orbits(width)),
                )
                self.assertEqual(
                    result["nonzero_minimum_norm_lifts_checked"],
                    (1 << width) ** 2 - 1,
                )

    def test_valuation_orbit_circuit_is_exact_but_still_more_expensive_than_direct(self):
        expected = {
            2: {"orbit_toffoli": 620, "direct_toffoli": 260,
                "orbit_qubits": 31, "direct_qubits": 16},
            3: {"orbit_toffoli": 12544, "direct_toffoli": 3447,
                "orbit_qubits": 50, "direct_qubits": 27},
        }
        for width in (2, 3):
            with self.subTest(width=width):
                report = self.width_reports[width]
                orbit = report["circuits"]["orbit_compressed_valuation"]
                direct = report["circuits"]["direct_valuation_digits"]
                verification = report["verification"]["valuation"]
                self.assertEqual(orbit["gates"]["toffoli"],
                                 expected[width]["orbit_toffoli"])
                self.assertEqual(direct["gates"]["toffoli"],
                                 expected[width]["direct_toffoli"])
                self.assertEqual(orbit["logical_qubits"],
                                 expected[width]["orbit_qubits"])
                self.assertEqual(direct["logical_qubits"],
                                 expected[width]["direct_qubits"])
                self.assertGreater(orbit["gates"]["toffoli"],
                                   direct["gates"]["toffoli"])
                self.assertTrue(verification["inverse_restores_every_basis_case"])
                self.assertTrue(verification["all_canonicalization_and_point_scratch_clean"])

    def test_valuation_unit_transform_is_the_dominant_unoptimized_component(self):
        for width in (2, 3):
            with self.subTest(width=width):
                report = self.width_reports[width]
                orbit = report["circuits"]["orbit_compressed_valuation"]
                self.assertTrue(report["comparison"]["valuation_unit_transform_is_dominant"])
                self.assertEqual(
                    set(orbit["component_gate_counts"]),
                    {
                        "valuation_bit_pair_canonicalizer_one_direction",
                        "canonical_representative_lookup_one_direction",
                        "controlled_curve_unit_transform",
                    },
                )
                self.assertGreater(
                    orbit["component_toffoli_counts"]["controlled_curve_unit_transform"],
                    orbit["component_toffoli_counts"]["valuation_bit_pair_canonicalizer_one_direction"],
                )

    def test_direct_script_execution_writes_both_width_reports(self):
        root = Path(__file__).resolve().parents[1]
        script = root / "scripts" / "toy_eisenstein_ring_qrom.py"
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "eisenstein-qrom.json"
            completed = subprocess.run(
                [sys.executable, str(script), "--width", "all",
                 "--output", str(output)],
                cwd=root, capture_output=True, text=True, check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(set(report["widths"]), {"2", "3"})
            self.assertEqual(
                report["widths"]["2"]["circuits"]["orbit_compressed_lexicographic"]["gates"]["toffoli"],
                692,
            )
            self.assertEqual(
                report["widths"]["3"]["circuits"]["orbit_compressed_lexicographic"]["gates"]["toffoli"],
                15930,
            )


if __name__ == "__main__":
    unittest.main()
