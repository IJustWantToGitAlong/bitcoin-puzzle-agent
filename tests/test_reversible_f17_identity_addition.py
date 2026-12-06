import unittest

from scripts.reversible_f17_identity_addition import (
    TOTAL_QUBITS,
    build_identity_addition_branch,
    pack_state,
    unpack_state,
    validate_circuit,
)


class ReversibleF17IdentityAdditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.circuit = build_identity_addition_branch()

    def test_all_14_by_14_group_pairs(self) -> None:
        report = validate_circuit(self.circuit)
        self.assertEqual(report["group_elements_including_infinity"], 14)
        self.assertEqual(report["ordered_group_pairs_checked"], 196)
        self.assertEqual(report["pairs_with_at_least_one_identity"], 27)
        self.assertEqual(report["basis_cases_checked"], 588)
        self.assertEqual(report["full_inverse_cases"], 588)
        self.assertEqual(report["qubits"], TOTAL_QUBITS)
        self.assertTrue(report["all_work_qubits_zero"])

    def test_identity_plus_finite_copies_finite_point(self) -> None:
        state = pack_state(None, (4, 2), 21, 10, 1)
        output = self.circuit.apply_batch([state])[0]
        p, q, out, workspace = unpack_state(output)
        self.assertEqual((p, q), (None, (4, 2)))
        self.assertEqual(out, (21 ^ 4, 10 ^ 2, 1))
        self.assertEqual(workspace, 0)

    def test_both_identity_toggles_infinity(self) -> None:
        state = pack_state(None, None, 21, 10, 0)
        output = self.circuit.apply_batch([state])[0]
        self.assertEqual(unpack_state(output)[2], (21, 10, 1))


if __name__ == "__main__":
    unittest.main()
