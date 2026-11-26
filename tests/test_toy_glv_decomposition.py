import math
import unittest

from scripts.toy_glv_decomposition import (
    decompose_toy_scalar,
    evaluate_curve,
    find_glv_toy_curve,
)


class ToyGLVDecompositionTests(unittest.TestCase):
    CURVES = ((7, 3, 13), (13, 2, 19), (31, 3, 43), (61, 2, 61))

    def test_selected_curves_have_prime_order_one_mod_three(self):
        for p, b, expected_q in self.CURVES:
            with self.subTest(p=p):
                curve = find_glv_toy_curve(p, b)
                self.assertEqual(curve["q"], expected_q)
                self.assertEqual(curve["q"] % 3, 1)
                self.assertEqual(pow(curve["beta"], 3, p), 1)
                self.assertEqual((curve["beta"]**2 + curve["beta"] + 1) % p, 0)
                self.assertEqual((curve["lambda"]**2 + curve["lambda"] + 1) % expected_q, 0)

    def test_every_toy_group_element_has_a_small_signed_decomposition(self):
        for p, b, expected_q in self.CURVES:
            with self.subTest(p=p):
                curve = find_glv_toy_curve(p, b)
                bound = math.isqrt(expected_q) + 1
                for k in range(expected_q):
                    k1, k2 = decompose_toy_scalar(k, expected_q, curve["lambda"])
                    self.assertEqual((k1 + curve["lambda"] * k2 - k) % expected_q, 0)
                    self.assertLessEqual(max(abs(k1), abs(k2)), bound)

    def test_exhaustive_point_identity_and_joint_multiplication(self):
        total = 0
        for p, b, expected_q in self.CURVES:
            with self.subTest(p=p):
                result = evaluate_curve(p, b)
                self.assertEqual(result["toy_group_elements_exhaustively_verified"], expected_q)
                self.assertTrue(all(row["decomposition_identity_verified"] for row in result["per_element_checks"]))
                self.assertTrue(all(row["joint_multiplication_verified"] for row in result["per_element_checks"]))
                total += expected_q
        self.assertEqual(total, 136)

    def test_glv_joint_counts_include_table_precomputation(self):
        for p, b, _ in self.CURVES:
            with self.subTest(p=p):
                result = evaluate_curve(p, b)
                naive = result["naive_binary_operation_counts"]["group_operations_total"]
                glv = result["glv_joint_operation_counts"]["group_operations_total_including_precompute"]
                self.assertLess(glv, naive)
                self.assertEqual(
                    result["glv_joint_operation_counts"]["table_precompute_additions_total"],
                    result["toy_group_elements_exhaustively_verified"],
                )

    def test_identity_element_decomposes_to_zero(self):
        self.assertEqual(decompose_toy_scalar(0, 13, 9), (0, 0))

    def test_curve_rejects_non_prime_order(self):
        with self.assertRaises(ValueError):
            find_glv_toy_curve(7, 1)

    def test_report_labels_toy_scope_and_excludes_real_scalar_search(self):
        from scripts.toy_glv_decomposition import build_report
        report = build_report()
        self.assertEqual(report["aggregate"]["toy_group_elements_checked"], 136)
        self.assertGreater(report["aggregate"]["pooled_operation_reduction_percent"], 0)
        self.assertIn("toy", report["classification"])
        self.assertFalse(report["safety"]["secp256k1_scalar_enumeration_performed"])
        self.assertFalse(report["safety"]["physical_qpu_jobs_submitted"])


if __name__ == "__main__":
    unittest.main()
