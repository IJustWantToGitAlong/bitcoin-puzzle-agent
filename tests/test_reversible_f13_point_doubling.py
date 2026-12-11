import unittest

from scripts.reversible_f13_point_doubling import (
    build_f13_point_doubling, validate_circuit,
)


class ReversibleF13PointDoublingTests(unittest.TestCase):
    def test_all_finite_points_and_arbitrary_output_patterns(self):
        report = validate_circuit(build_f13_point_doubling())
        self.assertEqual(report["finite_points_checked"], 18)
        self.assertEqual(report["output_patterns_per_point"], 3)
        self.assertEqual(report["basis_cases_checked"], 54)
        self.assertEqual(report["full_inverse_cases"], 54)
        self.assertTrue(report["all_input_points_preserved"])
        self.assertTrue(report["all_workspace_zero"])
        self.assertTrue(report["arbitrary_output_xor_patterns_checked"])
        self.assertFalse(report["lookup_table_used"])
        self.assertEqual(report["gate_alphabet"], ["X", "CX", "CCX"])
        self.assertIn("doubling only", report["scope_limit"])


if __name__ == "__main__":
    unittest.main()
