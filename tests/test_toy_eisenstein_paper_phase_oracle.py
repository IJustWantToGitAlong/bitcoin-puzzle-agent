import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from toy_eisenstein_paper_phase_oracle import build_report, run_case


class PaperCanonicalPhaseOracleTests(unittest.TestCase):
    def test_full_small_width_report_is_exhaustive_and_phase_clean(self):
        report = build_report()
        expected = {
            "2": {"raw": 16, "representatives": 4, "onehot": 2},
            "3": {"raw": 64, "representatives": 12, "onehot": 4},
        }
        for width, values in expected.items():
            curve = report["toy_curves"][width]
            self.assertEqual(curve["raw_residues_checked"], values["raw"])
            self.assertEqual(curve["canonical_representatives"], values["representatives"])
            self.assertEqual(curve["measurement_branches_checked"], 10)
            self.assertEqual(curve["phase_oracle"]["onehot_qubits"], values["onehot"])
            self.assertGreater(curve["phase_oracle"]["tree_internal_nodes"], 0)
            self.assertGreater(curve["phase_oracle"]["phase_function_calls"], 0)
            self.assertGreater(curve["phase_oracle"]["maximum_nonzero_cz_terms_over_branches"], 0)
            self.assertTrue(curve["all_conversion_maps_match_reference"])
            self.assertTrue(curve["all_unit_selection_outputs_exact"])
            self.assertTrue(curve["paper_phase_oracle_matches_independent_truth_table"])
            self.assertTrue(curve["phase_correction_removes_all_relative_phase"])
            self.assertTrue(curve["conversion_inverse_restores_all_raw_residues"])
            self.assertTrue(curve["all_internal_ancillas_clean"])
            resources = curve["resources"]
            self.assertEqual(
                resources["combined_total_toffoli"],
                resources["conversion_forward_toffoli"]
                + resources["select_mcarry_toffoli"]
                + resources["phase_oracle_toffoli"]
                + resources["conversion_inverse_toffoli"],
            )

    def test_forced_measurement_branch_corrects_phase_and_restores_input(self):
        result = run_case(3, force_outcome=1, seed=17)
        self.assertTrue(result["phase_oracle_matches_independent_truth_table"])
        self.assertTrue(result["phase_after_oracle_global"])
        self.assertTrue(result["descriptor_unchanged_by_phase_oracle"])
        self.assertTrue(result["canonical_address_unchanged_by_phase_oracle"])
        self.assertTrue(result["inverse_restores_raw_residues"])
        self.assertTrue(result["phase_after_inverse_global"])
        self.assertTrue(result["all_internal_ancillas_clean"])

    def test_report_identifies_toy_not_physical_results(self):
        report = build_report()
        self.assertIn("no physical QPU execution", report["classification"])
        self.assertTrue(report["toy_payload_model"]["not_a_curve_point_table"])
        self.assertTrue(report["toy_payload_model"]["not_a_full_qrom_payload_read_or_point_addition"])
        self.assertIn("controlled y-negation", report["next_milestone"])


if __name__ == "__main__":
    unittest.main()
