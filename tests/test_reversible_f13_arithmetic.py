import unittest

from scripts.reversible_f13_arithmetic import (
    FIELD,
    build_f13_modular_addition,
    build_f13_multiply_accumulate,
    validate_arithmetic,
)


class ReversibleF13ArithmeticTests(unittest.TestCase):
    def test_f13_addition_all_pairs_and_inverse(self):
        circuit = build_f13_modular_addition()
        for a in range(FIELD):
            for z in range(FIELD):
                state = a | (z << 4)
                out = circuit.apply_batch([state])[0]
                self.assertEqual(out & 15, a)
                self.assertEqual((out >> 4) & 15, (z + a) % FIELD)
                self.assertEqual((out >> 8) & 3, 0)
                self.assertEqual(circuit.inverse().apply_batch([out])[0], state)

    def test_f13_multiply_accumulate_exhaustive(self):
        circuit = build_f13_multiply_accumulate()
        states = [
            a | (z << 4) | (b << 11)
            for a in range(FIELD) for b in range(FIELD) for z in range(FIELD)
        ]
        outputs = circuit.apply_batch(states)
        for a in range(FIELD):
            for b in range(FIELD):
                for z in range(FIELD):
                    index = (a * FIELD + b) * FIELD + z
                    out = outputs[index]
                    self.assertEqual(out & 15, a)
                    self.assertEqual((out >> 4) & 15, (z + a * b) % FIELD)
                    self.assertEqual((out >> 11) & 15, b)
                    self.assertEqual((out >> 8) & 7, 0)

    def test_report_is_explicit_about_scope(self):
        report = validate_arithmetic()
        self.assertEqual(report["field"], "F_13")
        self.assertFalse("affine point-addition" in report["classification"])
        self.assertIn("not yet an affine point-addition", report["scope_limit"])


if __name__ == "__main__":
    unittest.main()
