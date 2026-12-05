"""Exhaustive group-law checks for the F17 toy elliptic curve.

These tests establish the classical reference behavior that a future
gate-level reversible point-addition circuit must reproduce. They do not
synthesize or simulate a quantum circuit.
"""
import unittest

from scripts.toy_elliptic_curve import ToyCurve


class ToyEllipticCurveExhaustiveTests(unittest.TestCase):
    def setUp(self) -> None:
        self.curve = ToyCurve(17, 1, 4)
        self.points = [
            (0, 2), (0, 15), (3, 0), (4, 2), (4, 15),
            (5, 7), (5, 10), (13, 2), (13, 15), (14, 5),
            (14, 12), (16, 6), (16, 11),
        ]
        self.group = [None, *self.points]

    def test_enumerated_group_has_fourteen_elements(self) -> None:
        self.assertEqual(len(self.group), 14)
        self.assertTrue(all(self.curve.is_on_curve(p) for p in self.group))

    def test_all_ordered_pairs_are_closed_and_commutative(self) -> None:
        for left in self.group:
            for right in self.group:
                with self.subTest(left=left, right=right):
                    result = self.curve.add(left, right)
                    self.assertIn(result, self.group)
                    self.assertEqual(result, self.curve.add(right, left))

    def test_identity_and_inverse_for_every_point(self) -> None:
        for point in self.group:
            with self.subTest(point=point):
                self.assertEqual(self.curve.add(None, point), point)
                self.assertEqual(self.curve.add(point, None), point)
                self.assertIsNone(
                    self.curve.add(point, self.curve.negate(point))
                )

    def test_associativity_for_every_triple(self) -> None:
        for left in self.group:
            for middle in self.group:
                for right in self.group:
                    with self.subTest(left=left, middle=middle, right=right):
                        lhs = self.curve.add(
                            self.curve.add(left, middle), right
                        )
                        rhs = self.curve.add(
                            left, self.curve.add(middle, right)
                        )
                        self.assertEqual(lhs, rhs)

    def test_order_two_point_doubles_to_infinity(self) -> None:
        point = (3, 0)
        self.assertTrue(self.curve.is_on_curve(point))
        self.assertEqual(self.curve.negate(point), point)
        self.assertIsNone(self.curve.add(point, point))

    def test_all_doublings_match_pair_addition_and_stay_on_curve(self) -> None:
        for point in self.group:
            with self.subTest(point=point):
                doubled = self.curve.add(point, point)
                self.assertIn(doubled, self.group)
                self.assertTrue(self.curve.is_on_curve(doubled))


if __name__ == "__main__":
    unittest.main()
