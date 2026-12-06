import unittest

from scripts.reversible_f17_branch_partition import classify_pair, validate_partition
from scripts.toy_elliptic_curve import ToyCurve


class ReversibleF17BranchPartitionTests(unittest.TestCase):
    def test_all_196_ordered_group_pairs_have_one_branch(self) -> None:
        report = validate_partition()
        self.assertEqual(report["group_order"], 14)
        self.assertEqual(report["ordered_pairs"], 196)
        self.assertEqual(
            report["branch_counts"],
            {"identity": 27, "distinct_x": 144, "doubling": 12, "equal_x_inverse": 13},
        )
        self.assertTrue(report["branch_predicates_pairwise_disjoint"])
        self.assertTrue(report["branch_predicates_exhaustive"])

    def test_order_two_doubling_is_owned_by_equal_x_inverse_branch(self) -> None:
        curve = ToyCurve(17, 1, 4)
        self.assertEqual(classify_pair(curve, (3, 0), (3, 0)), "equal_x_inverse")

    def test_inverse_pair_and_regular_doubling_are_disjoint(self) -> None:
        curve = ToyCurve(17, 1, 4)
        self.assertEqual(classify_pair(curve, (4, 2), (4, 15)), "equal_x_inverse")
        self.assertEqual(classify_pair(curve, (4, 2), (4, 2)), "doubling")


if __name__ == "__main__":
    unittest.main()
