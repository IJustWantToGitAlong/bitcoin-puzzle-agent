import unittest

from scripts.reversible_f13_distinct_x_addition import (
    build_f13_distinct_x_addition, validate_circuit,
)


class ReversibleF13DistinctXAdditionTests(unittest.TestCase):
    def test_all_distinct_x_pairs_and_arbitrary_output_patterns(self):
        report = validate_circuit(build_f13_distinct_x_addition())
        self.assertEqual(report["ordered_distinct_x_pairs"], 288)
        self.assertEqual(report["output_patterns_per_pair"], 3)
        self.assertEqual(report["basis_cases_checked"], 864)
        self.assertEqual(report["full_inverse_cases"], 864)
        self.assertTrue(report["all_workspace_zero"])
        self.assertTrue(report["all_input_points_preserved"])
        self.assertTrue(report["arbitrary_output_xor_patterns_checked"])
        self.assertEqual(report["gate_alphabet"], ["X", "CX", "CCX"])
        self.assertEqual(report["phase_gates"], 0)
        self.assertIn("distinct-x branch only", report["scope_limit"])


if __name__ == "__main__":
    unittest.main()
