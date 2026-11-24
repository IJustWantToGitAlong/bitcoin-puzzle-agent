import copy
import unittest

from scripts.verify_external_shor_ecdlp_snapshot import load_snapshot, verify_snapshot


class ExternalShorECDLPSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = load_snapshot()

    def test_snapshot_arithmetic_and_status_are_consistent(self):
        result = verify_snapshot(self.snapshot)
        self.assertEqual(result["candidate_score_exact"], "388171059155")
        self.assertAlmostEqual(result["candidate_reduction_vs_promoted_percent"], 4.403760135, places=8)
        self.assertFalse(result["candidate_officially_promoted"])

    def test_full_shor_metric_uses_t_model_not_toffoli(self):
        candidate = self.snapshot["candidate_submission"]
        self.assertEqual(candidate["score_metric"], "logical_qubits_times_t_model")
        self.assertEqual(candidate["qubits"] * candidate["t_model"], int(candidate["score_exact"]))
        self.assertNotEqual(candidate["qubits"] * candidate["toffoli_derived_upper_bound"], int(candidate["score_exact"]))

    def test_point_addition_scores_remain_separate(self):
        for record in self.snapshot["separate_point_addition_benchmarks"]:
            self.assertEqual(record["score_metric"], "qubits_times_toffoli")
            self.assertEqual(record["qubits"] * record["toffoli"], int(record["score_exact"]))
            self.assertIn("not a complete Shor", record["scope"])

    def test_candidate_must_not_be_mislabelled_as_promoted(self):
        changed = copy.deepcopy(self.snapshot)
        changed["candidate_submission"]["officially_promoted"] = True
        with self.assertRaisesRegex(ValueError, "not-yet-promoted"):
            verify_snapshot(changed)

    def test_candidate_success_bound_is_at_least_99_percent(self):
        changed = copy.deepcopy(self.snapshot)
        changed["candidate_submission"]["success_probability_lower_bound"] = 0.98
        with self.assertRaisesRegex(ValueError, "below 99"):
            verify_snapshot(changed)

    def test_nonstandard_axiom_is_rejected(self):
        changed = copy.deepcopy(self.snapshot)
        changed["candidate_submission"]["axioms"].append("sorryAx")
        with self.assertRaisesRegex(ValueError, "nonstandard axiom"):
            verify_snapshot(changed)

    def test_private_key_search_is_explicitly_absent(self):
        result = verify_snapshot(self.snapshot)
        self.assertFalse(self.snapshot["puzzle_71_relevance"]["private_key_search_performed"])
        self.assertTrue(result["puzzle_71_remains_address_only"])


if __name__ == "__main__":
    unittest.main()
