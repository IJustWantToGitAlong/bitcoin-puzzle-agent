import unittest

from scripts.reversible_f17_equal_x_inverse_branch import (
    TOTAL_QUBITS,
    build_equal_x_inverse_branch,
    pack_state,
    unpack_state,
    validate_circuit,
)


class ReversibleF17EqualXInverseBranchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.circuit = build_equal_x_inverse_branch()

    def test_all_ordered_finite_point_pairs(self) -> None:
        report = validate_circuit(self.circuit)
        self.assertEqual(report["finite_points"], 13)
        self.assertEqual(report["ordered_pairs_checked"], 169)
        self.assertEqual(report["exceptional_ordered_pairs"], 13)
        self.assertEqual(report["basis_cases_checked"], 507)
        self.assertEqual(report["full_inverse_cases"], 507)
        self.assertEqual(report["qubits"], TOTAL_QUBITS)
        self.assertTrue(report["all_work_qubits_zero"])

    def test_inverse_pair_toggles_infinity(self) -> None:
        state = pack_state((4, 2), (4, 15), 21, 10, 0)
        output = self.circuit.apply_batch([state])[0]
        p, q, out, workspace = unpack_state(output)
        self.assertEqual((p, q), ((4, 2), (4, 15)))
        self.assertEqual(out, (21, 10, 1))
        self.assertEqual(workspace, 0)

    def test_different_x_pair_does_not_toggle_infinity(self) -> None:
        state = pack_state((4, 2), (0, 2), 21, 10, 1)
        self.assertEqual(self.circuit.apply_batch([state]), [state])


if __name__ == "__main__":
    unittest.main()
