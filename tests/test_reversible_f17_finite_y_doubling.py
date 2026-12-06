import unittest

from scripts.reversible_f17_finite_y_doubling import (
    TOTAL_QUBITS,
    build_finite_y_doubling,
    pack_state,
    unpack_state,
    validate_circuit,
)


class ReversibleF17FiniteYDoublingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.circuit = build_finite_y_doubling()

    def test_all_finite_nonzero_y_points_and_output_patterns(self) -> None:
        report = validate_circuit(self.circuit)
        self.assertEqual(report["points_checked"], 12)
        self.assertEqual(report["output_patterns_per_point"], 3)
        self.assertEqual(report["basis_cases_checked"], 36)
        self.assertEqual(report["full_inverse_cases"], 36)
        self.assertEqual(report["qubits"], TOTAL_QUBITS)
        self.assertTrue(report["all_work_qubits_zero"])
        self.assertTrue(report["all_input_points_preserved"])

    def test_xor_output_and_preserved_infinity_flag(self) -> None:
        state = pack_state((4, 2), 31, 10, 1)
        output = self.circuit.apply_batch([state])[0]
        point, out, workspace = unpack_state(output)
        self.assertEqual(point, (4, 2))
        self.assertEqual(out[2], 1)
        self.assertEqual(workspace, 0)

    def test_inverse_restores_input(self) -> None:
        state = pack_state((4, 2), 21, 10, 1)
        output = self.circuit.apply_batch([state])[0]
        self.assertEqual(self.circuit.inverse().apply_batch([output]), [state])


if __name__ == "__main__":
    unittest.main()
