import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from toy_eisenstein_point_accumulator import BRANCH_MODES, build_report, run_case


class EisensteinPointAccumulatorTests(unittest.TestCase):
    def test_all_small_curve_residues_and_accumulator_states(self):
        report = build_report()
        expected = {
            "2": {"p": 13, "q": 19, "residues": 16, "reps": 4, "lanes": 304},
            "3": {"p": 67, "q": 73, "residues": 64, "reps": 12, "lanes": 4672},
        }
        for width, values in expected.items():
            curve = report["toy_curves"][width]
            self.assertEqual(curve["field_prime"], values["p"])
            self.assertEqual(curve["group_order"], values["q"])
            self.assertEqual(curve["raw_residues"], values["residues"])
            self.assertEqual(curve["canonical_representatives"], values["reps"])
            self.assertEqual(curve["basis_lanes_checked_per_branch"], values["lanes"])
            self.assertEqual(curve["measurement_branches_checked"], len(BRANCH_MODES))
            for key in (
                "all_conversion_maps_exact",
                "all_x_qrom_payloads_exact",
                "all_y_qrom_payloads_exact",
                "all_group_qrom_payloads_exact",
                "all_x_unit_selections_exact",
                "all_x_residuals_exact_mod_p",
                "all_deferred_phases_corrected",
                "one_combined_deferred_phase_oracle_per_run",
                "all_controlled_y_negations_exact",
                "all_group_unit_selections_exact",
                "all_identity_flags_exact",
                "all_group_index_accumulations_exact",
                "all_affine_point_addition_crosschecks_exact",
                "all_x_y_payloads_measured_in_x_basis",
                "all_group_qrom_payloads_uncomputed",
                "all_raw_residues_restored",
                "all_final_phases_global",
                "all_internal_ancillas_clean",
            ):
                self.assertTrue(curve[key], f"{width=}, {key=}")

    def test_forced_measurement_branch_corrects_combined_phase_and_cleans_payloads(self):
        result = run_case(3, force_outcome=1, seed=19)
        self.assertFalse(result["phase_before_correction_global"])
        self.assertTrue(result["deferred_phase_oracle_matches_truth_table"])
        self.assertTrue(result["deferred_phase_removed"])
        self.assertTrue(result["all_final_phases_global"])
        self.assertTrue(result["all_internal_ancillas_clean"])
        self.assertEqual(result["deferred_phase_oracle_calls"], 1)
        self.assertTrue(result["x_y_payloads_measured_in_x_basis"])
        self.assertTrue(result["group_qrom_payloads_uncomputed"])
        self.assertTrue(result["inverse_restores_raw_residues"])

    def test_payload_measurement_dot_returns_scalar_outcome_parity(self):
        from toy_eisenstein_point_accumulator import _Dot

        # A measurement outcome mask is either zero or all lanes. The
        # descriptor truth table needs the scalar outcome bit, not that mask.
        dot = _Dot([0b1111, 0, 0b1111])
        self.assertEqual(dot(0b001), 1)
        self.assertEqual(dot(0b010), 0)
        self.assertEqual(dot(0b101), 0)
        self.assertEqual(dot(0b111), 0)

    def test_phase_diagnostics_report_mismatches_after_lane_31(self):
        from toy_eisenstein_point_accumulator import _phase_alignment

        lane_count = 304
        all_lanes = (1 << lane_count) - 1
        mismatch = (1 << 113) | (1 << 250)
        result = _phase_alignment(mismatch, 0, all_lanes)
        self.assertEqual(result["mismatch_lanes"], 2)
        self.assertEqual(result["mismatch_sample"], [113, 250])

    def test_qrom_and_resource_counts_are_measurement_branch_invariant(self):
        zero = run_case(2, force_outcome=0)
        one = run_case(2, force_outcome=1)
        self.assertEqual(zero["resources"], one["resources"])
        expected_qrom_toffoli = 2 * (2 * 2 - 1) * 4
        self.assertEqual(zero["resources"]["x_qrom_toffoli"], expected_qrom_toffoli)
        self.assertEqual(zero["resources"]["y_qrom_toffoli"], expected_qrom_toffoli)
        self.assertEqual(zero["resources"]["group_qrom_toffoli"], expected_qrom_toffoli)
        self.assertEqual(
            zero["resources"]["group_qrom_uncompute_toffoli"],
            expected_qrom_toffoli,
        )

    def test_zero_digit_uses_explicit_identity_flag(self):
        from toy_eisenstein_point_accumulator import build_toy_table

        table = build_toy_table(2)
        zero_index = table["representative_index"][(0, 0)]
        zero_row = table["table_points"][zero_index]
        self.assertTrue(zero_row["infinity"])
        self.assertEqual(zero_row["group_scalar"], 0)
        self.assertEqual(zero_row["x"], 0)
        self.assertEqual(zero_row["y"], 0)

        report = build_report()
        w2 = report["toy_curves"]["2"]
        self.assertTrue(w2["all_group_qrom_payloads_exact"])
        self.assertTrue(w2["all_group_qrom_payloads_uncomputed"])
        self.assertTrue(w2["all_affine_point_addition_crosschecks_exact"])
        self.assertIn("point at infinity", report["zero_digit_policy"])

    def test_report_distinguishes_group_index_from_affine_point_addition(self):
        report = build_report()
        self.assertIn("not a reversible", report["limitations"][1])
        self.assertIn("no physical QPU execution", report["classification"])


if __name__ == "__main__":
    unittest.main()
