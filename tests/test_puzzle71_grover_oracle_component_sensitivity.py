import unittest

from scripts.puzzle71_grover_oracle_component_sensitivity import build_report


class GroverOracleComponentSensitivityTests(unittest.TestCase):
    def test_query_count_and_window_model(self):
        report = build_report()
        self.assertEqual(report["ideal_grover_iterations"], 26986075409)
        self.assertEqual(report["window_model"]["windows"], 5)
        self.assertEqual(report["window_model"]["last_window_bits"], 6)

    def test_ec_toffoli_sensitivity_is_compute_uncompute_and_separate(self):
        report = build_report()
        by_name = {s["name"]: s for s in report["point_addition_scenarios"]}
        self.assertEqual(by_name["Conservative windowed ping-pong"]["ec_toffolis_per_phase_oracle_compute_uncompute"], "12530000")
        self.assertEqual(by_name["Conservative windowed ping-pong"]["ec_toffolis_across_ideal_grover_iterations"], "338135524874770000")
        self.assertEqual(by_name["Targeted zero-payload repair"]["ec_toffolis_across_ideal_grover_iterations"], "366018706443934896.58650")
        self.assertIn("not a complete oracle", by_name["Targeted zero-payload repair"]["classification"])

    def test_hash_t_gates_are_not_combined_with_toffolis(self):
        report = build_report()
        hash_component = report["hash_component"]
        self.assertEqual(hash_component["total_relative_phase_t_gates_across_ideal_grover_iterations"], "10846243428385280")
        self.assertEqual(hash_component["total_standard_synthesis_t_gates_across_ideal_grover_iterations"], "25255188532266740")
        self.assertNotIn("combined_gate_total", report)

    def test_correctness_caveats_are_preserved(self):
        report = build_report()
        repair = next(s for s in report["point_addition_scenarios"] if s["name"] == "Targeted zero-payload repair")
        self.assertEqual(repair["validation_failures"], 0)
        self.assertEqual(repair["validation_samples"], 100000)
        self.assertIn("structured supported-input counterexamples", repair["correctness_note"])


if __name__ == "__main__":
    unittest.main()
