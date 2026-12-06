import unittest

from scripts.reversible_f17_branch_selectors import (
    TOTAL_QUBITS,
    build_branch_selector_circuit,
    pack_state,
    unpack_state,
    validate_circuit,
)


class ReversibleF17BranchSelectorsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.circuit = build_branch_selector_circuit()

    def test_all_196_group_pairs_and_three_selector_patterns(self) -> None:
        report = validate_circuit(self.circuit)
        self.assertEqual(report["group_order"], 14)
        self.assertEqual(report["ordered_pairs_checked"], 196)
        self.assertEqual(report["basis_cases_checked"], 588)
        self.assertEqual(report["full_inverse_cases"], 588)
        self.assertEqual(
            report["branch_counts"],
            {"identity": 27, "distinct_x": 144, "doubling": 12, "equal_x_inverse": 13},
        )
        self.assertTrue(report["all_selectors_one_hot"])
        self.assertTrue(report["all_branch_selectors_exhaustive"])
        self.assertTrue(report["all_work_qubits_zero"])
        self.assertEqual(report["qubits"], TOTAL_QUBITS)

    def test_selector_xor_preserves_arbitrary_pattern(self) -> None:
        state = pack_state((4, 2), (4, 15), 5)
        result = self.circuit.apply_batch([state])[0]
        p, q, selectors, workspace = unpack_state(result)
        self.assertEqual((p, q), ((4, 2), (4, 15)))
        self.assertEqual(selectors, 5 ^ (1 << (25 - 22)))  # inverse selector is bit 3
        self.assertEqual(workspace, 0)


if __name__ == "__main__":
    unittest.main()
