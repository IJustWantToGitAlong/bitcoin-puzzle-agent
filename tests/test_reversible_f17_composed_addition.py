import unittest

from scripts.reversible_f17_composed_addition import (
    build_composed_f17_addition,
    validate_circuit,
)


class ReversibleF17ComposedAdditionTests(unittest.TestCase):
    def test_all_group_pairs_all_branches_and_full_inverse(self) -> None:
        report = validate_circuit(build_composed_f17_addition())
        self.assertEqual(report["group_order"], 14)
        self.assertEqual(report["ordered_group_pairs_checked"], 196)
        self.assertEqual(report["basis_cases_checked"], 588)
        self.assertEqual(report["full_inverse_cases"], 588)
        self.assertEqual(
            report["branch_counts"],
            {"identity": 27, "distinct_x": 144, "doubling": 12, "equal_x_inverse": 13},
        )
        self.assertTrue(report["all_inputs_preserved"])
        self.assertTrue(report["all_workspace_zero"])
        self.assertTrue(report["all_output_patterns_correct"])
        self.assertTrue(report["full_inverse_restores_all_inputs"])
        self.assertEqual(report["controlled_candidate_output_copies"], 20)
        self.assertEqual(report["gate_alphabet"], ["X", "CX", "CCX"])
        self.assertEqual(report["phase_gates"], 0)
        self.assertTrue(report["coherent_permutation_unitary"])


if __name__ == "__main__":
    unittest.main()
