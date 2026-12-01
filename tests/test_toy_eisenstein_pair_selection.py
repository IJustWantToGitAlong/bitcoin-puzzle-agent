import unittest

from scripts.toy_eisenstein_pair_selection import (
    CURVES,
    build_report,
    run_controlled_y_negation_case,
    run_modular_add_case,
    run_pair_selection_case,
    run_optimized_select_mcarry_case,
)


class EisensteinPairSelectionTests(unittest.TestCase):
    def test_modular_addition_exhaustive_and_phase_clean(self):
        for curve in CURVES:
            p = curve["field_prime"]
            for force in (0, 1):
                result = run_modular_add_case(p, force_outcome=force)
                self.assertTrue(result["exact"])
                self.assertTrue(result["relative_phase_absent"])
                self.assertTrue(result["clean_ancillas"])
            for seed in range(4):
                result = run_modular_add_case(p, seed=seed)
                self.assertTrue(result["exact"])
                self.assertTrue(result["relative_phase_absent"])
                self.assertTrue(result["clean_ancillas"])

    def test_pair_selection_all_x_and_units_and_exact_inverse(self):
        for curve in CURVES:
            p, beta = curve["field_prime"], curve["beta"]
            for force in (0, 1):
                result = run_pair_selection_case(p, beta, force_outcome=force)
                self.assertTrue(result["forward_matches_classical_pair_rule"])
                self.assertTrue(result["forward_relative_phase_absent"])
                self.assertTrue(result["inverse_restores_both_registers"])
                self.assertTrue(result["unit_controls_unchanged"])
                self.assertTrue(result["inverse_relative_phase_absent"])
                self.assertTrue(result["all_internal_ancillas_clean"])
            for seed in range(8):
                result = run_pair_selection_case(p, beta, seed=seed)
                self.assertTrue(result["forward_matches_classical_pair_rule"])
                self.assertTrue(result["forward_relative_phase_absent"])
                self.assertTrue(result["inverse_restores_both_registers"])
                self.assertTrue(result["unit_controls_unchanged"])
                self.assertTrue(result["inverse_relative_phase_absent"])
                self.assertTrue(result["all_internal_ancillas_clean"])

    def test_controlled_y_negation_all_field_values_and_sign_bits(self):
        for curve in CURVES:
            p = curve["field_prime"]
            for force in (0, 1):
                result = run_controlled_y_negation_case(p, force_outcome=force)
                self.assertTrue(result["exact"])
                self.assertTrue(result["relative_phase_absent"])
                self.assertTrue(result["clean_ancillas"])
            for seed in range(8):
                result = run_controlled_y_negation_case(p, seed=seed)
                self.assertTrue(result["exact"])
                self.assertTrue(result["relative_phase_absent"])
                self.assertTrue(result["clean_ancillas"])

    def test_optimized_select_mcarry_all_branches_and_multipliers(self):
        for curve in CURVES:
            p, beta = curve["field_prime"], curve["beta"]
            for multiplier in (1, 3):
                for force in (0, 1):
                    result = run_optimized_select_mcarry_case(
                        p, beta, multiplier, force_outcome=force
                    )
                    self.assertTrue(result["forward_matches_classical_pair_rule_mod_p"])
                    self.assertTrue(result["phase_oracle_matches_expected_truth_table"])
                    self.assertTrue(result["phase_after_correction_global"])
                    self.assertTrue(result["unit_controls_unchanged"])
                    self.assertTrue(result["address_and_sign_unchanged"])
                    self.assertTrue(result["all_internal_ancillas_clean"])
                    if force == 1:
                        self.assertFalse(result["phase_before_correction_global"])
                for seed in range(8):
                    result = run_optimized_select_mcarry_case(
                        p, beta, multiplier, seed=seed
                    )
                    self.assertTrue(result["forward_matches_classical_pair_rule_mod_p"])
                    self.assertTrue(result["phase_oracle_matches_expected_truth_table"])
                    self.assertTrue(result["phase_after_correction_global"])
                    self.assertTrue(result["unit_controls_unchanged"])
                    self.assertTrue(result["address_and_sign_unchanged"])
                    self.assertTrue(result["all_internal_ancillas_clean"])

    def test_optimized_select_mcarry_resource_counts_and_deferred_records(self):
        expected = {
            "W=2": {
                "toffoli": 26, "measurements": 22, "peak": 14,
                "phase_toffoli": 34, "phase_measurements": 34, "phase_peak": 23,
                "combined_peak": 23, "total_toffoli": 60,
            },
            "W=3": {
                "toffoli": 47, "measurements": 37, "peak": 20,
                "phase_toffoli": 138, "phase_measurements": 138, "phase_peak": 38,
                "combined_peak": 38, "total_toffoli": 185,
            },
        }
        report = build_report()
        for label, values in expected.items():
            optimized = report["toy_curves"][label]["optimized_select_mcarry"]
            self.assertEqual(optimized["forward_toffoli"], values["toffoli"])
            self.assertEqual(optimized["x_measurements"], values["measurements"])
            self.assertEqual(optimized["phase_records"], 6)
            self.assertEqual(optimized["standalone_peak_live_qubits"], values["peak"])
            self.assertEqual(optimized["phase_oracle"]["toffoli"], values["phase_toffoli"])
            self.assertEqual(optimized["phase_oracle"]["x_measurements"], values["phase_measurements"])
            self.assertEqual(optimized["phase_oracle"]["peak_live_qubits"], values["phase_peak"])
            self.assertEqual(optimized["phase_oracle"]["combined_peak_live_qubits"], values["combined_peak"])
            self.assertEqual(optimized["total_forward_toffoli_including_phase_oracle"], values["total_toffoli"])
            self.assertEqual(optimized["all_x_sign_unit_cases_checked_per_multiplier"], 6 * report["toy_curves"][label]["field_prime"])
            self.assertTrue(optimized["deferred_phase_oracle_matches_independent_truth_table"])
            self.assertTrue(optimized["some_branches_require_deferred_phase"])

    def test_reference_toffoli_counts(self):
        expected = {
            "W=2": {"modular_add": 15, "pair_forward": 31, "pair_both": 62, "y_negation": 10},
            "W=3": {"modular_add": 27, "pair_forward": 57, "pair_both": 114, "y_negation": 18},
        }
        report = build_report()
        for label, values in expected.items():
            curve = report["toy_curves"][label]
            self.assertEqual(curve["modular_add"]["forward_toffoli"], values["modular_add"])
            self.assertEqual(curve["pair_unit_selection"]["forward_counts"]["toffoli"], values["pair_forward"])
            self.assertEqual(curve["pair_unit_selection"]["both_directions"]["toffoli"], values["pair_both"])
            self.assertEqual(curve["controlled_y_negation"]["forward_toffoli"], values["y_negation"])

    def test_report_distinguishes_reference_from_optimized_paper_gadget(self):
        report = build_report()
        self.assertIn("optimized_select_mcarry", report["method"])
        self.assertTrue(any("No physical QPU" in item for item in report["limitations"]))
        self.assertIn("caterpillar-tree phase oracle", report["next_milestone"])


if __name__ == "__main__":
    unittest.main()
