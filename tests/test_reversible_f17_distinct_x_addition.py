import unittest

from scripts.reversible_f17_distinct_x_addition import (
    TOTAL_QUBITS,
    build_distinct_x_affine_addition,
    pack_state,
    unpack_state,
    validate_circuit,
)


class ReversibleF17DistinctXAdditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.circuit = build_distinct_x_affine_addition()

    def test_exhaustive_distinct_x_affine_addition(self) -> None:
        report = validate_circuit(self.circuit)
        self.assertEqual(report["distinct_x_point_pairs"], 144)
        self.assertEqual(report["output_patterns_per_pair"], 3)
        self.assertEqual(report["basis_cases_checked"], 432)
        self.assertEqual(report["qubits"], TOTAL_QUBITS)
        self.assertTrue(report["all_work_qubits_zero"])
        self.assertTrue(report["all_input_points_preserved"])
        self.assertTrue(report["full_inverse_cases"] == 432)

    def test_xor_output_semantics(self) -> None:
        state = pack_state((4, 2), (0, 2), 31, 10, 1)
        output = self.circuit.apply_batch([state])[0]
        p, q, out, workspace = unpack_state(output)
        self.assertEqual((p, q), ((4, 2), (0, 2)))
        self.assertEqual(out[2], 1)
        self.assertEqual(workspace, 0)

    def test_inverse_restores_a_basis_state(self) -> None:
        state = pack_state((4, 2), (0, 2), 21, 10, 1)
        output = self.circuit.apply_batch([state])[0]
        self.assertEqual(self.circuit.inverse().apply_batch([output]), [state])


if __name__ == "__main__":
    unittest.main()
