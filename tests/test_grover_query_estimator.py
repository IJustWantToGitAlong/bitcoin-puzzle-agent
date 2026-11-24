import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from grover_query_estimator import estimate_grover_search, build_puzzle71_report, build_component_sensitivity


class GroverQueryEstimatorTests(unittest.TestCase):
    def test_four_item_one_target_search(self):
        estimate = estimate_grover_search(4, 1)
        self.assertEqual(estimate["optimal_iterations_assuming_known_M"], 1)
        self.assertAlmostEqual(estimate["single_run_success_probability"], 1.0, places=12)
        self.assertAlmostEqual(estimate["classical_expected_queries_random_order"], 2.5)
        self.assertEqual(estimate["classical_expected_queries_exact"], "5/2")

    def test_two_item_tie_uses_random_guess_without_oracle(self):
        estimate = estimate_grover_search(2, 1)
        self.assertEqual(estimate["optimal_iterations_assuming_known_M"], 0)
        self.assertAlmostEqual(estimate["single_run_success_probability"], 0.5)
        self.assertEqual(estimate["single_run_success_probability_lower_bound_exact"], "0")
        self.assertAlmostEqual(estimate["classical_expected_queries_random_order"], 1.5)
        self.assertEqual(estimate["classical_expected_queries_exact"], "3/2")
        self.assertIsNone(estimate["quantum_expected_phase_oracle_queries_with_restart"])
        self.assertIsNone(estimate["ideal_query_ratio_classical_over_quantum"])

    def test_sixteen_item_one_target_search(self):
        estimate = estimate_grover_search(16, 1)
        self.assertEqual(estimate["optimal_iterations_assuming_known_M"], 3)
        self.assertGreater(estimate["single_run_success_probability"], 0.95)
        self.assertLess(estimate["single_run_success_probability"], 1.0)
        self.assertEqual(estimate["single_run_success_probability_lower_bound_exact"], "14/15")

    def test_puzzle71_query_count_and_classical_comparison(self):
        report = build_puzzle71_report()["puzzle71_restricted_domain"]
        self.assertEqual(report["candidate_domain_size"], str(1 << 70))
        self.assertEqual(report["optimal_iterations_assuming_known_M"], 26986075409)
        self.assertGreater(report["single_run_success_probability"], 0.999999999)
        self.assertEqual(report["single_run_success_probability_lower_bound_exact"], f"{(1 << 70) - 2}/{(1 << 70) - 1}")
        self.assertIn("IEEE-754 double", report["single_run_success_probability_float_note"])
        self.assertAlmostEqual(report["classical_expected_queries_random_order"], float(((1 << 70) + 1) / 2))
        self.assertEqual(report["classical_expected_queries_formula"], "(N+1)/(M+1)")
        self.assertEqual(report["classical_expected_queries_exact"], f"{(1 << 70) + 1}/2")
        self.assertGreater(report["ideal_query_ratio_classical_over_quantum"], 2.1e10)
        self.assertIsNone(report["oracle_gate_cost"])
        self.assertIsNone(report["physical_runtime"])

    def test_multiple_marked_items(self):
        estimate = estimate_grover_search(64, 4)
        self.assertEqual(estimate["marked_items"], 4)
        self.assertAlmostEqual(estimate["classical_expected_queries_random_order"], 13.0)
        self.assertEqual(estimate["classical_expected_queries_exact"], "13")
        self.assertGreater(estimate["single_run_success_probability"], 0.95)

    def test_component_sensitivity_is_labeled_and_arithmetic_is_exact(self):
        scenario = build_component_sensitivity(26986075409)
        self.assertEqual(scenario["windowed_additions_per_scalar_multiplier"], 5)
        self.assertEqual(scenario["ec_toffoli_per_phase_oracle_compute_uncompute"], 16841610)
        self.assertEqual(scenario["total_ec_toffoli_for_grover_iterations"], 454488957468968490)
        self.assertEqual(scenario["total_hash_t_gates_for_grover_iterations"], 10846243428385280)
        self.assertEqual(scenario["standard_hash_t_gates_per_phase_oracle_compute_uncompute"], 935860)
        self.assertEqual(scenario["total_standard_hash_t_gates_for_grover_iterations"], 25255188532266740)
        self.assertEqual(scenario["point_add_source"], "https://arxiv.org/abs/2609.09582")
        self.assertIsNone(scenario["physical_runtime"])

    def test_invalid_component_sensitivity_inputs(self):
        with self.assertRaises(ValueError):
            build_component_sensitivity(0)
        with self.assertRaises(ValueError):
            build_component_sensitivity(10, window_bits=0)

    def test_invalid_domains(self):
        with self.assertRaises(ValueError):
            estimate_grover_search(1, 1)
        with self.assertRaises(ValueError):
            estimate_grover_search(8, 0)
        with self.assertRaises(ValueError):
            estimate_grover_search(8, 8)


if __name__ == "__main__":
    unittest.main()
