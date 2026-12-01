import unittest

from scripts.toy_eisenstein_pair_selection import (
    CURVES,
    build_report,
    run_controlled_y_negation_case,
    run_modular_add_case,
    run_pair_selection_case,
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
        self.assertIn("not_the_optimized_paper_gadget", report["method"])
        self.assertTrue(any("No physical QPU" in item for item in report["limitations"]))
        self.assertIn("deferred digit phase oracle", report["next_milestone"])


if __name__ == "__main__":
    unittest.main()
