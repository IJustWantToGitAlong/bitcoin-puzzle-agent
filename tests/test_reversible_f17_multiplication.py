import unittest

from scripts.reversible_f17_multiplication import (
    TOTAL_CLEAN_ANCILLAS,
    TOTAL_QUBITS,
    build_f17_variable_multiply_accumulate,
    pack_state,
    unpack_state,
    validate_circuit,
)


class ReversibleF17MultiplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.circuit = build_f17_variable_multiply_accumulate()

    def test_exhaustive_variable_products(self) -> None:
        report = validate_circuit(self.circuit)
        self.assertEqual(report["exhaustive_product_pairs"], 17 * 17)
        self.assertEqual(report["qubits"], TOTAL_QUBITS)
        self.assertEqual(report["clean_ancillas"], TOTAL_CLEAN_ANCILLAS)
        self.assertTrue(report["inverse_restoration_cases"] > 0)

    def test_accumulator_values_and_input_registers(self) -> None:
        states = [
            pack_state(a, b, z)
            for a, b, z in ((1, 2, 3), (3, 5, 7), (16, 16, 16), (0, 9, 8))
        ]
        outputs = self.circuit.apply_batch(states)
        expected = [
            (a, b, (z + a * b) % 17, 0)
            for a, b, z in ((1, 2, 3), (3, 5, 7), (16, 16, 16), (0, 9, 8))
        ]
        self.assertEqual([unpack_state(value) for value in outputs], expected)

    def test_gate_network_uses_only_x_and_ccx(self) -> None:
        self.assertGreater(len(self.circuit.gates), 0)
        self.assertEqual({gate[0] for gate in self.circuit.gates}, {"X", "CCX"})


if __name__ == "__main__":
    unittest.main()
