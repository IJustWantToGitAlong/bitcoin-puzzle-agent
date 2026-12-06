import unittest

from scripts.reversible_f17_order_two_doubling import (
    TOTAL_QUBITS,
    build_order_two_doubling,
    pack_state,
    unpack_state,
    validate_circuit,
)


class ReversibleF17OrderTwoDoublingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.circuit = build_order_two_doubling()

    def test_all_affine_points_and_output_patterns(self) -> None:
        report = validate_circuit(self.circuit)
        self.assertEqual(report["affine_points_checked"], 13)
        self.assertEqual(report["basis_cases_checked"], 39)
        self.assertEqual(report["full_inverse_cases"], 39)
        self.assertEqual(report["qubits"], TOTAL_QUBITS)
        self.assertTrue(report["all_work_qubits_zero"])

    def test_order_two_point_toggles_infinity_only(self) -> None:
        state = pack_state((3, 0), 21, 10, 0)
        output = self.circuit.apply_batch([state])[0]
        point, out, workspace = unpack_state(output)
        self.assertEqual(point, (3, 0))
        self.assertEqual(out, (21, 10, 1))
        self.assertEqual(workspace, 0)

    def test_non_order_two_point_is_unchanged(self) -> None:
        state = pack_state((4, 2), 21, 10, 1)
        output = self.circuit.apply_batch([state])[0]
        self.assertEqual(output, state)


if __name__ == "__main__":
    unittest.main()
