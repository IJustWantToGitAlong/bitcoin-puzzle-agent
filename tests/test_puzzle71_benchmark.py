import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from puzzle71_benchmark import (
    EXPECTED_COMPRESSED_PUBKEY, EXPECTED_HASH160, one_check
)


class Puzzle71BenchmarkTests(unittest.TestCase):
    def test_known_scalar_one_vector(self):
        pubkey, hash160 = one_check()
        self.assertEqual(pubkey, EXPECTED_COMPRESSED_PUBKEY)
        self.assertEqual(hash160, EXPECTED_HASH160)


if __name__ == "__main__":
    unittest.main()
