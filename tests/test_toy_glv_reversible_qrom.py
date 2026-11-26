import unittest

from scripts.toy_glv_reversible_qrom import (
    ANCILLA_START,
    INPUT_BITS,
    OUTPUT_BITS,
    Q,
    TOTAL_QUBITS,
    apply_circuit,
    apply_inverse,
    build_qrom_gates,
    build_report,
    expected_output_word,
    input_state,
    verify_circuit,
)


class ToyGLVReversibleQROMTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gates = build_qrom_gates()

    def test_circuit_resource_counts_are_reproducible(self):
        report = build_report()
        self.assertEqual(report["registers"]["total_logical_qubits"], TOTAL_QUBITS)
        self.assertEqual(report["gate_counts"]["toffoli_total"], 670)
        self.assertEqual(report["gate_counts"]["toffoli_predicate_compute_uncompute"], 8 * Q)
        self.assertEqual(
            report["gate_counts"]["toffoli_output_xor"],
            report["gate_counts"]["toffoli_total"] - 8 * Q,
        )

    def test_all_six_bit_inputs_map_to_expected_xor_output(self):
        for k in range(1 << INPUT_BITS):
            with self.subTest(k=k):
                actual = apply_circuit(input_state(k), self.gates)
                self.assertEqual(actual, input_state(k, expected_output_word(k)))

    def test_invalid_inputs_are_identity(self):
        for k in range(Q, 1 << INPUT_BITS):
            with self.subTest(k=k):
                self.assertEqual(apply_circuit(input_state(k), self.gates), input_state(k))

    def test_output_register_is_xored_not_overwritten(self):
        for k in range(1 << INPUT_BITS):
            prior = ((k * 73) ^ 0xA5) & ((1 << OUTPUT_BITS) - 1)
            expected = prior ^ expected_output_word(k)
            self.assertEqual(apply_circuit(input_state(k, prior), self.gates), input_state(k, expected))

    def test_ancillas_are_clean_and_inverse_restores_input(self):
        ancilla_mask = ((1 << 4) - 1) << ANCILLA_START
        for k in range(1 << INPUT_BITS):
            initial = input_state(k)
            transformed = apply_circuit(initial, self.gates)
            self.assertEqual(transformed & ancilla_mask, 0)
            self.assertEqual(apply_inverse(transformed, self.gates), initial)

    def test_sparse_superposition_is_preserved_coherently(self):
        report = verify_circuit(self.gates)
        self.assertTrue(report["two_branch_superposition_preserved"])
        self.assertTrue(report["all_ancillas_clean"])

    def test_report_disclaims_scalable_or_secp256k1_scope(self):
        report = build_report()
        self.assertFalse(report["safety"]["secp256k1_scalar_enumeration_performed"])
        self.assertFalse(report["safety"]["physical_qpu_jobs_submitted"])
        self.assertFalse(report["method"]["point_addition_included"])
        self.assertFalse(report["method"]["qrom_optimized"])
        self.assertIn("not a scalable arithmetic decomposition", " ".join(report["limitations"]))


if __name__ == "__main__":
    unittest.main()
