import unittest

from scripts.reversible_f13_modular_inverse import (
    build_f13_modular_inverse,
    pack_state,
    unpack_state,
    validate_inverse,
)


class ReversibleF13ModularInverseTests(unittest.TestCase):
    def test_all_inputs_and_arbitrary_output_patterns(self):
        circuit = build_f13_modular_inverse()
        states = [pack_state(x, out) for x in range(13) for out in range(13)]
        outputs = circuit.apply_batch(states)
        for x in range(13):
            value = 0 if x == 0 else pow(x, -1, 13)
            for out in range(13):
                got_x, got_out, workspace = unpack_state(outputs[x * 13 + out])
                self.assertEqual((got_x, got_out, workspace), (x, (out + value) % 13, 0))

    def test_full_inverse_restores_every_basis_case(self):
        circuit = build_f13_modular_inverse()
        states = [pack_state(x, out) for x in range(13) for out in range(13)]
        self.assertEqual(circuit.inverse().apply_batch(circuit.apply_batch(states)), states)

    def test_report_scope_and_gate_alphabet(self):
        report = validate_inverse()
        self.assertEqual(report["basis_cases_checked"], 169)
        self.assertTrue(report["all_workspace_zero"])
        self.assertTrue(report["full_inverse_restores_all_inputs"])
        self.assertFalse(report["lookup_table_used"])
        self.assertEqual(report["gate_alphabet"], ["X", "CX", "CCX"])
        self.assertIn("not yet affine point addition", report["scope_limit"])


if __name__ == "__main__":
    unittest.main()
