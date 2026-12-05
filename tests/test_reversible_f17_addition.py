import unittest

from scripts.reversible_f17_addition import (
    ANCILLA_COUNT,
    TOTAL_QUBITS,
    build_f17_modular_addition,
    build_f17_constant_translation,
    build_f17_constant_multiply_accumulate,
    build_f17_modular_subtraction,
    pack_state,
    unpack_state,
    validate_circuit,
)


class ReversibleF17AdditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.circuit = build_f17_modular_addition()

    def test_exhaustive_valid_addition_and_inverse(self) -> None:
        report = validate_circuit(self.circuit)
        self.assertEqual(report["exhaustive_addition_input_pairs"], 17 * 17)
        self.assertTrue(report["inverse_restoration_checked"])
        self.assertEqual(report["qubits"], TOTAL_QUBITS)
        self.assertEqual(report["clean_ancillas"], ANCILLA_COUNT)

    def test_inverse_circuit_performs_exhaustive_subtraction(self) -> None:
        circuit = build_f17_modular_subtraction()
        for x in range(17):
            for z in range(17):
                output = circuit.apply_basis(pack_state(x, z))
                self.assertEqual(unpack_state(output), (x, (z - x) % 17, 0))
                self.assertEqual(circuit.inverse().apply_basis(output), pack_state(x, z))

    def test_all_constant_translations_exhaustively(self) -> None:
        for amount in range(17):
            circuit = build_f17_constant_translation(amount)
            for z in range(17):
                initial = pack_state(0, z)
                output = circuit.apply_basis(initial)
                self.assertEqual(unpack_state(output), (0, (z + amount) % 17, 0))
                self.assertEqual(circuit.inverse().apply_basis(output), initial)

    def test_constant_multiply_accumulate_by_three_exhaustively(self) -> None:
        circuit = build_f17_constant_multiply_accumulate(3)
        for a in range(17):
            for z in range(17):
                initial = pack_state(a, z)
                output = circuit.apply_basis(initial)
                self.assertEqual(unpack_state(output), (a, (z + 3 * a) % 17, 0))
                self.assertEqual(circuit.inverse().apply_basis(output), initial)

    def test_all_constant_multipliers_compute_products_exhaustively(self) -> None:
        # With z=0, multiply-accumulate yields the product c*a mod 17.
        for multiplier in range(17):
            circuit = build_f17_constant_multiply_accumulate(multiplier)
            for a in range(17):
                initial = pack_state(a, 0)
                output = circuit.apply_basis(initial)
                self.assertEqual(unpack_state(output), (a, (multiplier * a) % 17, 0))
                self.assertEqual(circuit.inverse().apply_basis(output), initial)

    def test_multiply_accumulate_multiplier_reduces_modulo_seventeen(self) -> None:
        circuit = build_f17_constant_multiply_accumulate(20)
        for a, z in ((0, 0), (1, 2), (8, 9), (16, 16)):
            output = circuit.apply_basis(pack_state(a, z))
            self.assertEqual(unpack_state(output), (a, (z + 3 * a) % 17, 0))

    def test_gate_level_network_uses_only_x_and_ccx(self) -> None:
        self.assertGreater(len(self.circuit.gates), 0)
        self.assertEqual(
            {gate[0] for gate in self.circuit.gates},
            {"X", "CCX"},
        )

    def test_input_registers_preserved_and_workspace_clean(self) -> None:
        for x, z in ((0, 0), (16, 16), (1, 16), (8, 9), (3, 14)):
            output = self.circuit.apply_basis(pack_state(x, z))
            self.assertEqual(unpack_state(output), (x, (x + z) % 17, 0))

    def test_invalid_z_encodings_are_fixed(self) -> None:
        # The circuit's explicitly chosen extension leaves z=17..31 fixed.
        # The valid x register remains unchanged; this is not field arithmetic
        # on invalid encodings.
        for x in range(17):
            for z in range(17, 32):
                output = self.circuit.apply_basis(pack_state(x, z))
                self.assertEqual(unpack_state(output), (x, z, 0))


if __name__ == "__main__":
    unittest.main()
