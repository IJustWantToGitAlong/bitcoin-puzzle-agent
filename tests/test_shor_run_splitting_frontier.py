import unittest
from decimal import Decimal

from scripts.shor_run_splitting_frontier import (
    BASELINE_QUBITS, BASELINE_RUNS, BASELINE_TOFFOLI, TRIALS, build_report,
)


class ShorRunSplittingFrontierTests(unittest.TestCase):
    def test_baseline_volume_matches_paper(self):
        baseline = build_report()["baseline"]
        self.assertEqual(baseline["largest_run_volume"], BASELINE_QUBITS * BASELINE_TOFFOLI)
        self.assertEqual(baseline["total_volume"], BASELINE_RUNS * baseline["largest_run_volume"])
        self.assertEqual(baseline["largest_run_volume"], 57194779776)
        self.assertEqual(baseline["total_volume"], 171584339328)

    def test_all_reported_configuration_ratios_reproduce(self):
        rows = build_report()["configurations"]
        self.assertEqual(len(rows), 3)
        for row in rows:
            with self.subTest(config=row["id"]):
                self.assertTrue(row["arithmetic_matches_reported_rounding"])
                self.assertEqual(row["trials_succeeded"], TRIALS)
                self.assertEqual(row["trials_total"], TRIALS)

    def test_best_run_resource_totals(self):
        rows = build_report()["configurations"]
        best = next(row for row in rows if row["id"] == "mixed_radix_root_sign")
        self.assertEqual(best["runs"], 102)
        self.assertEqual(best["logical_qubits_per_run"], 1246)
        self.assertEqual(best["toffoli_per_run"], 11866224)
        self.assertEqual(best["largest_run_volume"], 14785315104)
        self.assertEqual(best["total_volume"], 1508102140608)
        self.assertEqual(best["total_toffoli"], 1210354848)
        self.assertAlmostEqual(float(best["per_run_toffoli_over_baseline_exact"]), 0.3022844, places=6)
        self.assertAlmostEqual(float(best["total_toffoli_over_baseline_exact"]), 10.2776688, places=6)
        self.assertAlmostEqual(float(best["largest_run_shrink_factor_exact"]), 3.86835, places=4)

    def test_zero_failure_bound_is_not_physical_evidence(self):
        report = build_report()
        evidence = report["trial_evidence"]
        lower = Decimal(evidence["one_sided_exact_binomial_lower_bound"])
        self.assertGreater(lower, Decimal("0.9945"))
        self.assertLess(lower, Decimal("0.9946"))
        self.assertEqual(evidence["joint_confidence_reported"], "at least 0.95")
        self.assertFalse(evidence["project_reran_trials"])
        self.assertFalse(evidence["project_reran_circuit_checks"])
        self.assertFalse(evidence["project_reran_gate_stream_replay"])
        self.assertIn("no trial or circuit replay performed", report["classification"])
        self.assertFalse(report["hardware_execution"]["physical_qpu_execution_claimed"])

    def test_window_table_reduction_is_not_equated_to_gate_reduction(self):
        options = {row["name"]: row for row in build_report()["window_options"]}
        signed = options["signed 16-bit on borrowed core"]
        orbit = options["unit-orbit W=8"]
        self.assertEqual(signed["table_points"], 32768)
        self.assertEqual(orbit["table_points"], 10924)
        reduction = 1 - orbit["toffoli"] / signed["toffoli"]
        self.assertAlmostEqual(reduction, 0.0447, places=3)

    def test_hash160_only_scope_is_explicit(self):
        relevance = build_report()["puzzle_71_relevance"]
        self.assertTrue(relevance["shor_requires_public_curve_point"])
        self.assertFalse(relevance["directly_solves_current_target"])
        self.assertFalse(relevance["private_key_or_candidate_scalar_search_performed"])


if __name__ == "__main__":
    unittest.main()
