import unittest

from scripts.reversible_f17_modular_inverse import (
    TOTAL_QUBITS,
    build_f17_modular_inverse_translation,
    pack_state,
    unpack_state,
    validate_circuit,
)


class ReversibleF17ModularInverseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.circuit = build_f17_modular_inverse_translation()

    def test_exhaustive_inverse_translation_and_clean_workspace(self) -> None:
        report = validate_circuit(self.circuit)
        self.assertEqual(report["exhaustive_input_pairs"], 17 * 17)
        self.assertEqual(report["qubits"], TOTAL_QUBITS)
        self.assertTrue(report["all_intermediate_registers_uncomputed"])
        self.assertTrue(report["all_work_ancillas_zero"])

    def test_zero_policy_and_nonzero_inverses(self) -> None:
        states = [pack_state(x, 0) for x in (0, 1, 2, 4, 8, 16)]
        outputs = self.circuit.apply_batch(states)
        values = [unpack_state(value)[:2] for value in outputs]
        self.assertEqual(values, [(x, (pow(x, 15, 17) if x else 0)) for x in (0, 1, 2, 4, 8, 16)])
        self.assertTrue(all(unpack_state(value)[2] == 0 for value in outputs))

    def test_exact_full_circuit_inverse(self) -> None:
        states = [pack_state(x, z) for x, z in ((0, 0), (1, 16), (3, 5), (8, 9), (16, 16))]
        outputs = self.circuit.apply_batch(states)
        self.assertEqual(self.circuit.inverse().apply_batch(outputs), states)

    def test_primitive_gate_set(self) -> None:
        self.assertEqual({gate[0] for gate in self.circuit.gates}, {"X", "CX", "CCX"})


if __name__ == "__main__":
    unittest.main()
