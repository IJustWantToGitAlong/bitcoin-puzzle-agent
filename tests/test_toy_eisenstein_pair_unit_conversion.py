import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.toy_eisenstein_pair_unit_conversion import (
    SUPPORTED_WIDTHS,
    build_report,
    canonicalize_residue,
    decode_descriptor,
    pair_unit_select_x,
    pair_unit_select_x_inverse,
    simulate_x_basis_uncompute,
    simulate_split_address_qrom_uncompute,
)
from scripts.toy_eisenstein_ring_qrom import CURVES, enumerate_ring_orbits


class ToyEisensteinPairUnitConversionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report()

    def test_canonical_descriptor_is_bijective_on_every_toy_residue(self):
        for width in SUPPORTED_WIDTHS:
            modulus = 1 << width
            descriptors = set()
            for a in range(modulus):
                for b in range(modulus):
                    descriptor = canonicalize_residue((a, b), width)
                    self.assertEqual(decode_descriptor(descriptor, width), (a, b))
                    descriptors.add(descriptor[:2])
            self.assertEqual(
                len(descriptors),
                len(enumerate_ring_orbits(width)),
            )

    def test_canonical_representatives_cover_each_six_unit_orbit_once(self):
        for width in SUPPORTED_WIDTHS:
            modulus = 1 << width
            canonical_by_residue = {}
            for a in range(modulus):
                for b in range(modulus):
                    canonical_by_residue[(a, b)] = canonicalize_residue(
                        (a, b), width
                    )[:2]
            for _, members in enumerate_ring_orbits(width):
                images = {canonical_by_residue[member] for member in members}
                self.assertEqual(len(images), 1)

    def test_pair_arithmetic_selects_all_three_unit_images_and_inverts(self):
        for width in SUPPORTED_WIDTHS:
            cfg = CURVES[width]
            p, beta = cfg["field_prime"], cfg["beta"]
            for x_value in range(p):
                beta_x = beta * x_value % p
                for unit_power in range(3):
                    selected, residual = pair_unit_select_x(
                        x_value, beta_x, unit_power, p
                    )
                    self.assertEqual(
                        selected,
                        pow(beta, unit_power, p) * x_value % p,
                    )
                    self.assertEqual(
                        pair_unit_select_x_inverse(
                            selected, residual, unit_power, p
                        ),
                        (x_value, beta_x),
                    )

    def test_pair_selection_matches_every_toy_curve_digit(self):
        for width in SUPPORTED_WIDTHS:
            result = self.report["widths"][str(width)]["pair_selection"]
            residue_count = (1 << width) ** 2
            self.assertEqual(result["residues_checked"], residue_count)
            self.assertEqual(
                result["curve_point_selection_checks"],
                residue_count,
            )
            self.assertTrue(
                result["all_selected_points_match_direct_toy_scalar_multiplication"]
            )
            self.assertTrue(result["all_pair_and_y_sign_operations_invertible"])
            self.assertEqual(result["table_payload_registers"], 3)
            self.assertEqual(result["preexpanded_table_payload_registers"], 5)
            self.assertEqual(
                result["table_payload_register_reduction_percent"], 40.0
            )
            self.assertFalse(result["pair_arithmetic_compiled_to_toffoli"])

    def test_generic_in_place_converter_is_exhaustive_and_reversible(self):
        expected_forward_toffoli = {2: 702, 3: 7553}
        for width in SUPPORTED_WIDTHS:
            conversion = self.report["widths"][str(width)]["conversion"]
            self.assertEqual(
                conversion["valid_basis_inputs_checked"],
                (1 << width) ** 2,
            )
            self.assertTrue(conversion["all_work_ancillas_clean"])
            self.assertTrue(
                conversion["inverse_restores_input_and_descriptor_ancillas"]
            )
            self.assertEqual(
                conversion["forward"]["toffoli"],
                expected_forward_toffoli[width],
            )
            self.assertEqual(
                conversion["both_directions_toffoli"],
                2 * expected_forward_toffoli[width],
            )
            self.assertEqual(conversion["descriptor_qubits"], 3)
            self.assertEqual(conversion["clean_work_ancillas"], 2 * width)

    def test_x_basis_measurement_and_cz_feed_forward_restore_coherence(self):
        result = simulate_x_basis_uncompute()
        self.assertTrue(result["outcomes_uniform"])
        self.assertTrue(result["demonstrates_generic_measurement_assisted_uncomputation"])
        self.assertFalse(result["reproduces_paper_unit_orbit_carry_network"])
        self.assertAlmostEqual(
            result["negative_control_m1_fidelity_without_cz"], 0.25
        )
        for branch in result["branches"]:
            self.assertAlmostEqual(branch["probability"], 0.5)
            self.assertAlmostEqual(
                branch["data_fidelity_after_feed_forward_cz"], 1.0
            )

    def test_split_address_qrom_measurement_cleanup_restores_coherence(self):
        result = simulate_split_address_qrom_uncompute()
        self.assertTrue(result["outcomes_uniform"])
        self.assertTrue(result["demonstrates_split_address_qrom_measurement_cleanup"])
        self.assertFalse(result["scales_to_full_256_bit_payload_or_16_bit_address"])
        self.assertEqual(result["address_split"], [1, 1])
        self.assertEqual(result["decoder_toffolis_per_branch"], 4)
        self.assertEqual(result["cz_fixups_when_measurement_is_one"], 3)
        self.assertAlmostEqual(
            result["negative_control_m1_fidelity_without_fixup"], 0.25
        )
        for branch in result["branches"]:
            self.assertAlmostEqual(branch["probability"], 0.5)
            self.assertAlmostEqual(
                branch["data_fidelity_after_split_address_fixup"], 1.0
            )
            self.assertAlmostEqual(
                branch["clean_decoder_flag_probability"], 1.0
            )

    def test_report_labels_uncompiled_and_non_hardware_components(self):
        self.assertIn("no physical QPU execution", self.report["classification"])
        self.assertTrue(any(
            "not the paper's optimized valuation circuit" in item
            for item in self.report["limits"]
        ))
        self.assertTrue(any(
            "has not been decomposed into a Toffoli circuit" in item
            for item in self.report["limits"]
        ))
        self.assertTrue(any(
            "not the paper's full carry-measurement" in item
            for item in self.report["limits"]
        ))

    def test_cli_writes_reproducible_json_report(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "pair-conversion.json"
            subprocess.run(
                [
                    sys.executable,
                    "scripts/toy_eisenstein_pair_unit_conversion.py",
                    "--width",
                    "2",
                    "--output",
                    str(output),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            saved = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(list(saved["widths"]), ["2"])
            self.assertEqual(
                saved["widths"]["2"]["conversion"]["valid_basis_inputs_checked"],
                16,
            )


if __name__ == "__main__":
    unittest.main()
