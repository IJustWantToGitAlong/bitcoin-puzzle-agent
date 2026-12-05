import unittest

from scripts.toy_elliptic_curve import ToyCurve


class ToyEllipticCurveTests(unittest.TestCase):
    def setUp(self) -> None:
        self.curve = ToyCurve(17, 1, 4)
        self.generator = (4, 2)
        self.target = (16, 6)

    def test_curve_and_known_multiples(self) -> None:
        expected = [
            None, (4, 2), (5, 7), (16, 6),
            (16, 11), (5, 10), (4, 15),
        ]
        self.assertTrue(all(self.curve.is_on_curve(p) for p in expected))
        self.assertEqual(
            [self.curve.multiply(k, self.generator) for k in range(7)],
            expected,
        )

    def test_prime_order_and_known_answer_dlp(self) -> None:
        self.assertEqual(self.curve.point_order(self.generator), 7)
        self.assertEqual(self.curve.discrete_log(
            self.generator, self.target, order=7
        ), 3)

    def test_identity_inverse_and_doubling(self) -> None:
        infinity = None
        self.assertEqual(self.curve.add(self.generator, infinity), self.generator)
        self.assertIsNone(self.curve.add(
            self.generator, self.curve.negate(self.generator)
        ))
        self.assertEqual(self.curve.add(self.generator, self.generator), (5, 7))

    def test_negative_and_zero_scalars(self) -> None:
        self.assertIsNone(self.curve.multiply(0, self.generator))
        self.assertEqual(self.curve.multiply(-1, self.generator),
                         self.curve.negate(self.generator))
        self.assertEqual(self.curve.multiply(-3, self.generator),
                         self.curve.negate(self.target))

    def test_rejects_invalid_curve_and_points(self) -> None:
        with self.assertRaises(ValueError):
            ToyCurve(15, 1, 4)
        with self.assertRaises(ValueError):
            ToyCurve(17, 0, 0)
        with self.assertRaises(ValueError):
            self.curve.add((0, 0), self.generator)
        with self.assertRaises(ValueError):
            self.curve.multiply(1, (17, 2))

    def test_rejects_wrong_order_and_nonmember_target(self) -> None:
        with self.assertRaises(ValueError):
            self.curve.discrete_log(self.generator, self.target, order=6)
        with self.assertRaises(ValueError):
            self.curve.discrete_log(self.generator, (0, 2), order=7)

    def test_point_order_limit(self) -> None:
        with self.assertRaises(ValueError):
            self.curve.point_order(self.generator, max_steps=6)


if __name__ == "__main__":
    unittest.main()
