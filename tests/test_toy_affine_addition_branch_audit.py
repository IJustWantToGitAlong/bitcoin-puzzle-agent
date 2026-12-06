import unittest

from scripts.toy_affine_addition_branch_audit import (
    BRANCHES,
    build_report,
    classify_pair,
)


class ToyAffineAdditionBranchAuditTests(unittest.TestCase):
    def test_all_f17_ordered_point_pairs_are_partitioned(self):
        report = build_report()
        self.assertEqual(report["curve"]["group_elements_including_infinity"], 14)
        self.assertEqual(report["curve"]["ordered_pairs"], 196)
        self.assertEqual(
            report["branch_counts"],
            {
                "identity": 27,
                "distinct_x": 144,
                "doubling": 12,
                "inverse_pair": 12,
                "order_two_doubling": 1,
            },
        )
        self.assertEqual(sum(report["branch_counts"].values()), 196)
        for key, value in report["verification"].items():
            if type(value) is bool:
                self.assertTrue(value, key)
        self.assertEqual(report["verification"]["regular_inverse_attempts"], 156)
        self.assertEqual(report["verification"]["zero_denominator_inverse_attempts"], 0)
        self.assertEqual(set(report["branch_counts"]), set(BRANCHES))

    def test_order_two_doubling_is_separate_from_regular_doubling(self):
        result = classify_pair((3, 0), (3, 0))
        self.assertEqual(result["branch"], "order_two_doubling")
        self.assertIsNone(result["result"])
        self.assertEqual(result["denominator"], 0)
        self.assertIsNone(result["slope"])
        self.assertFalse(result["inverse_attempted"])

    def test_inverse_pair_never_requests_a_modular_inverse(self):
        result = classify_pair((0, 2), (0, 15))
        self.assertEqual(result["branch"], "inverse_pair")
        self.assertIsNone(result["result"])
        self.assertEqual(result["denominator"], 0)
        self.assertIsNone(result["slope"])
        self.assertFalse(result["inverse_attempted"])

    def test_regular_branches_have_nonzero_denominators(self):
        for left, right in (((0, 2), (4, 2)), ((4, 2), (4, 2))):
            result = classify_pair(left, right)
            self.assertIn(result["branch"], ("distinct_x", "doubling"))
            self.assertNotEqual(result["denominator"], 0)
            self.assertIsNotNone(result["slope"])


if __name__ == "__main__":
    unittest.main()
