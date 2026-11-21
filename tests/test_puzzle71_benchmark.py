import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from puzzle71_benchmark import (
    EXPECTED_COMPRESSED_PUBKEY, EXPECTED_HASH160, one_check,
    expected_candidate_checks, format_expected_checks, PUZZLE71_CANDIDATES
)


class Puzzle71BenchmarkTests(unittest.TestCase):
    def test_known_scalar_one_vector(self):
        pubkey, hash160 = one_check()
        self.assertEqual(pubkey, EXPECTED_COMPRESSED_PUBKEY)
        self.assertEqual(hash160, EXPECTED_HASH160)

    def test_exact_uniform_random_order_expectation(self):
        expected = expected_candidate_checks(PUZZLE71_CANDIDATES)
        self.assertEqual(expected.numerator, PUZZLE71_CANDIDATES + 1)
        self.assertEqual(expected.denominator, 2)
        self.assertEqual(format_expected_checks(expected), f"{PUZZLE71_CANDIDATES // 2}.5")


if __name__ == "__main__":
    unittest.main()
