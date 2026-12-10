import unittest

from scripts.f13_point_addition_branch_audit import (
    BRANCHES, audit_branch_partition, classify_pair,
)
from scripts.toy_eisenstein_ring_qrom import curve_points


class F13PointAdditionBranchAuditTests(unittest.TestCase):
    def test_all_361_ordered_pairs_have_one_valid_branch(self):
        report = audit_branch_partition()
        self.assertEqual(report["group_size_including_infinity"], 19)
        self.assertEqual(report["ordered_pairs_checked"], 361)
        self.assertTrue(report["branches_mutually_exclusive_and_exhaustive"])
        self.assertTrue(report["all_sums_checked_against_independent_classical_group_law"])
        self.assertFalse(report["reversible_selector_built"])
        self.assertEqual(
            report["branch_counts"],
            {
                "identity_left": 19,
                "identity_right": 18,
                "distinct_x": 288,
                "doubling": 18,
                "inverse_pair": 18,
            },
        )
        self.assertEqual(set(report["branch_counts"]), set(BRANCHES))

    def test_classifier_is_total_on_curve_group(self):
        group = curve_points(13, 2)
        labels = [classify_pair(p, q) for p in group for q in group]
        self.assertEqual(len(labels), 361)
        self.assertEqual(set(labels), set(BRANCHES))


if __name__ == "__main__":
    unittest.main()
