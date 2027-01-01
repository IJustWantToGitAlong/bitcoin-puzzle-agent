import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from puzzle71_candidate_search import (
    PUZZLE_START, PUZZLE_END, derive_hashes, scan
)


class Puzzle71CandidateSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import coincurve  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("coincurve is required for real secp256k1 tests")

    def test_scalar_one_matches_both_published_hash160_vectors(self):
        hashes = derive_hashes(1)
        self.assertEqual(hashes["compressed"], "751e76e8199196d454941c45d1b3a323f1433bd6")
        self.assertEqual(hashes["uncompressed"], "91b24bf9f5288532960ac687abb035127b1d28a5")

    def test_bounded_scan_finds_test_vector(self):
        report = scan(PUZZLE_START, 1,
                      target=derive_hashes(PUZZLE_START)["compressed"],
                      modes=("compressed",))
        self.assertTrue(report.match_found)
        self.assertEqual(report.matched_scalar_hex, hex(PUZZLE_START))
        self.assertEqual(report.candidates_checked, 1)

    def test_bounded_scan_reports_real_nonmatch(self):
        report = scan(PUZZLE_START, 2, target="00" * 20)
        self.assertFalse(report.match_found)
        self.assertEqual(report.candidates_checked, 2)
        self.assertEqual(report.end_hex, hex(PUZZLE_START + 1))
        self.assertGreater(report.candidates_per_second, 0)

    def test_rejects_ranges_outside_puzzle_interval(self):
        with self.assertRaises(ValueError):
            scan(PUZZLE_START - 1, 1)
        with self.assertRaises(ValueError):
            scan(PUZZLE_END, 2)

    def test_uncompressed_test_vector_is_checked(self):
        report = scan(PUZZLE_START, 1,
                      target=derive_hashes(PUZZLE_START)["uncompressed"],
                      modes=("uncompressed",))
        self.assertTrue(report.match_found)
        self.assertEqual(report.compression_modes_checked, ["uncompressed"])
        self.assertEqual(report.matched_scalar_hex, hex(PUZZLE_START))

    def test_rejects_malformed_target(self):
        with self.assertRaises(ValueError):
            scan(PUZZLE_START, 1, target="not-a-hash160")

    def test_rejects_empty_or_unknown_compression_modes(self):
        with self.assertRaises(ValueError):
            scan(PUZZLE_START, 1, modes=())
        with self.assertRaises(ValueError):
            scan(PUZZLE_START, 1, modes=("hybrid",))

    def test_rejects_invalid_scalar(self):
        with self.assertRaises(ValueError):
            derive_hashes(0)


if __name__ == "__main__":
    unittest.main()
