import unittest

from scripts.reversible_f13_branch_audit import audit_f13_branches


class ReversibleF13BranchAuditTests(unittest.TestCase):
    def test_all_f13_group_pairs_are_partitioned(self):
        report = audit_f13_branches()
        self.assertEqual(report["group_order"], 19)
        self.assertEqual(report["ordered_group_pairs_checked"], 361)
        self.assertEqual(
            report["branch_counts"],
            {"identity": 37, "distinct_x": 288, "doubling": 18, "inverse_pair": 18},
        )
        self.assertEqual(report["order_two_points"], [])
        self.assertTrue(report["all_ordinary_denominators_nonzero"])
        self.assertTrue(report["all_pairs_classified_exactly_once"])

    def test_audit_does_not_claim_reversible_point_addition(self):
        report = audit_f13_branches()
        self.assertIn("classical", report["classification"])
        self.assertIn("not a reversible", report["scope_limit"])


if __name__ == "__main__":
    unittest.main()
