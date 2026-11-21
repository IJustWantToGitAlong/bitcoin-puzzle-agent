import unittest

from scripts.puzzle71_gpu_feasibility import CANDIDATES, SCENARIOS, build_report, years


class GpuFeasibilityTests(unittest.TestCase):
    def test_exact_candidate_count(self):
        self.assertEqual(CANDIDATES, 1 << 70)
        report = build_report()
        self.assertEqual(report["expected_checks_under_uniform_key_assumption"], f"{CANDIDATES // 2}.5")
        self.assertEqual(report["expected_checks_formula"], "(N+1)/2")

    def test_expected_hit_is_half_full_interval(self):
        rate = SCENARIOS[0]["checks_per_second"]
        self.assertAlmostEqual(years(CANDIDATES, rate) / 2,
                               years(CANDIDATES // 2, rate))

    def test_report_labels_external_scenarios(self):
        report = build_report()
        self.assertIn("not project measurements", report["classification"])
        self.assertEqual(len(report["scenarios"]), 2)
        self.assertTrue(all(row["source"].startswith("https://")
                            for row in report["scenarios"]))
        self.assertTrue(all(row["full_interval_years"] >
                            row["expected_hit_years_uniform_assumption"]
                            for row in report["scenarios"]))


if __name__ == "__main__":
    unittest.main()
