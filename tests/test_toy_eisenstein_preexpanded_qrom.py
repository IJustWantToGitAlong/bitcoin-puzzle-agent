import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.toy_eisenstein_preexpanded_qrom import (
    append_mcx_pattern,
    build_report,
    build_width_report,
)


class ToyEisensteinPreexpandedQROMTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report()
        cls.widths = cls.report["widths"]

    def test_exhaustive_basis_inverse_and_clean_scratch(self):
        for width, expected in ((2, 16), (3, 64)):
            with self.subTest(width=width):
                verification = self.widths[str(width)]["verification"]
                self.assertEqual(verification["basis_residues_checked"], expected)
                self.assertEqual(verification["nonzero_xor_targets_checked"], expected)
                self.assertTrue(verification["inverse_restores_every_basis_case"])
                self.assertTrue(
                    verification["all_descriptor_payload_and_ancilla_scratch_clean"]
                )
                self.assertTrue(
                    verification["all_outputs_match_classical_minimum_norm_digit_points"]
                )
                self.assertTrue(
                    verification["three_branch_basis_permutation_preserved"]
                )
                self.assertFalse(verification["physical_superposition_simulator_used"])

    def test_preexpanded_selection_reduces_toffolis_against_anf_orbit_baseline(self):
        expected = {
            "2": {"direct": 260, "prior": 620, "preexpanded": 264},
            "3": {"direct": 3447, "prior": 12544, "preexpanded": 3401},
        }
        for width, values in expected.items():
            with self.subTest(width=width):
                report = self.widths[width]
                self.assertEqual(report["direct"]["resources"]["toffoli"],
                                 values["direct"])
                self.assertEqual(
                    report["coherent_anf_orbit_baseline"]["resources"]["toffoli"],
                    values["prior"],
                )
                self.assertEqual(
                    report["preexpanded_orbit"]["resources"]["toffoli"],
                    values["preexpanded"],
                )
                self.assertLess(
                    report["preexpanded_orbit"]["resources"]["toffoli"],
                    report["coherent_anf_orbit_baseline"]["resources"]["toffoli"],
                )

    def test_toffoli_qubit_volume_still_loses_to_direct_toy_qrom(self):
        for width in ("2", "3"):
            with self.subTest(width=width):
                report = self.widths[width]
                self.assertGreater(
                    report["comparison"][
                        "preexpanded_to_direct_toffoli_qubit_volume_factor"
                    ],
                    2.0,
                )
                self.assertGreater(
                    report["preexpanded_orbit"]["logical_qubits"],
                    report["direct"]["logical_qubits"],
                )

    def test_resource_tradeoff_and_table_compression_are_explicit(self):
        expected = {
            "2": {"representatives": 4, "table_reduction": 75.0,
                  "qubits": 41, "depth": 203},
            "3": {"representatives": 12, "table_reduction": 81.25,
                  "qubits": 69, "depth": 3416},
        }
        for width, values in expected.items():
            with self.subTest(width=width):
                report = self.widths[width]
                self.assertEqual(report["unit_orbit_representatives"],
                                 values["representatives"])
                self.assertAlmostEqual(
                    report["table_point_reduction_vs_direct_percent"],
                    values["table_reduction"],
                )
                self.assertEqual(report["preexpanded_orbit"]["logical_qubits"],
                                 values["qubits"])
                self.assertEqual(
                    report["preexpanded_orbit"]["resources"][
                        "asap_depth_all_to_all_emitted_order_upper_bound"
                    ],
                    values["depth"],
                )
                self.assertFalse(
                    report["preexpanded_orbit"]["resources"][
                        "depth_is_optimized_or_hardware_measured"
                    ]
                )

    def test_negative_control_helper_rejects_malformed_values(self):
        with self.assertRaises(ValueError):
            append_mcx_pattern([], [1, 2], [0], 3, [])
        with self.assertRaises(ValueError):
            append_mcx_pattern([], [1], [2], 3, [])

    def test_safety_and_method_boundaries_are_explicit(self):
        self.assertFalse(self.report["safety"]["real_secp256k1_scalar_search_performed"])
        self.assertFalse(self.report["safety"]["private_key_material_generated_or_stored"])
        self.assertFalse(self.report["safety"]["transactions_constructed_or_signed"])
        self.assertFalse(self.report["safety"]["physical_qpu_jobs_submitted"])
        for width in ("2", "3"):
            with self.subTest(width=width):
                limits = self.widths[width]["method_limits"]
                self.assertTrue(any("measured-carry" in item for item in limits))
                self.assertTrue(any("340-Toffoli" in item for item in limits))
                self.assertTrue(any("not a physical" in item or "physical QPU" in item
                                    for item in limits))

    def test_direct_script_execution_writes_both_width_reports(self):
        root = Path(__file__).resolve().parents[1]
        script = root / "scripts" / "toy_eisenstein_preexpanded_qrom.py"
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "preexpanded.json"
            completed = subprocess.run(
                [sys.executable, str(script), "--width", "all",
                 "--output", str(output)],
                cwd=root, capture_output=True, text=True, check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(set(report["widths"]), {"2", "3"})
            self.assertEqual(
                report["widths"]["3"]["preexpanded_orbit"]["resources"]["toffoli"],
                3401,
            )


if __name__ == "__main__":
    unittest.main()
