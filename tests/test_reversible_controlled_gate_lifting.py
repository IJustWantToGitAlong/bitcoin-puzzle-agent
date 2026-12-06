import unittest

from scripts.reversible_controlled_gate_lifting import (
    apply_basis,
    lift_controlled_circuit,
    lift_controlled_gate,
)


class ReversibleControlledGateLiftingTests(unittest.TestCase):
    def test_controlled_x_matches_truth_table(self) -> None:
        lifted = lift_controlled_gate(("X", 2), 0, 3)
        for selector in (0, 1):
            for target in (0, 1):
                state = selector | (target << 2)
                result = apply_basis(lifted, state)
                self.assertEqual((result >> 3) & 1, 0)
                self.assertEqual((result >> 2) & 1, target ^ selector)

    def test_controlled_cx_matches_truth_table(self) -> None:
        lifted = lift_controlled_gate(("CX", 0, 1), 2, 3)
        for selector in (0, 1):
            for control in (0, 1):
                for target in (0, 1):
                    state = selector << 2 | control | (target << 1)
                    result = apply_basis(lifted, state)
                    self.assertEqual((result >> 3) & 1, 0)
                    self.assertEqual((result >> 1) & 1, target ^ (selector & control))

    def test_controlled_ccx_matches_truth_table_and_cleans_ancilla(self) -> None:
        lifted = lift_controlled_gate(("CCX", 0, 1, 2), 3, 4)
        for selector in (0, 1):
            for a in (0, 1):
                for b in (0, 1):
                    for target in (0, 1):
                        state = selector << 3 | a | (b << 1) | (target << 2)
                        result = apply_basis(lifted, state)
                        self.assertEqual((result >> 4) & 1, 0)
                        self.assertEqual((result >> 2) & 1, target ^ (selector & a & b))

    def test_controlled_circuit_is_noop_when_selector_zero_and_reversible(self) -> None:
        branch = (("X", 0), ("CX", 0, 1), ("CCX", 0, 1, 2))
        lifted = lift_controlled_circuit(branch, selector=3, ancilla=4)
        for data in range(8):
            for selector in (0, 1):
                state = data | (selector << 3)
                result = apply_basis(lifted, state)
                self.assertEqual((result >> 4) & 1, 0)
                if selector == 0:
                    self.assertEqual(result, state)
                else:
                    self.assertEqual(result & 7, apply_basis(branch, data))
                self.assertEqual(apply_basis(tuple(reversed(lifted)), result), state)

    def test_rejects_wire_aliasing(self) -> None:
        with self.assertRaises(ValueError):
            lift_controlled_gate(("CCX", 0, 1, 2), selector=2, ancilla=3)
        with self.assertRaises(ValueError):
            lift_controlled_gate(("X", 0), selector=1, ancilla=0)


if __name__ == "__main__":
    unittest.main()
