import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from verify_puzzle71_reports import verify_reports, ADDRESS, HASH160, START, END, CANDIDATES

class Puzzle71ReportConsistencyTests(unittest.TestCase):
    def setUp(self):
        self.analysis = {
            "puzzle_id": 71, "address": ADDRESS, "hash160": HASH160,
            "published_hash160_matches": True,
            "range_start_hex": hex(START), "range_end_hex": hex(END),
            "candidate_count_exact": str(CANDIDATES),
            "expected_hash160_checks_under_uniform_key_assumption": f"{CANDIDATES // 2}.5",
        }
        rate = 50000.0
        expected = (CANDIDATES + 1) / 2
        year = 365.25 * 86400
        self.benchmark = {
            "benchmark_scope": "fixed scalar=1 known-answer repetition; not a key search",
            "known_answer": {"passed": True},
            "puzzle71_candidate_count": str(CANDIDATES),
            "expected_checks_under_uniform_key_assumption": f"{CANDIDATES // 2}.5",
            "projection_using_best_measured_rate": {
                "rate_checks_per_second": rate,
                "full_interval": {"seconds": CANDIDATES / rate, "years_365_25d": CANDIDATES / rate / year},
                "expected_hit": {"seconds": expected / rate, "years_365_25d": expected / rate / year},
            },
        }
        self.chain = {
            "address": ADDRESS, "private_key_search_performed": False,
            "transaction_constructed_or_signed": False, "global_public_key_status": "not_assessed",
        }

    def test_consistent_reports_pass(self):
        self.assertEqual(verify_reports(self.analysis, self.benchmark, self.chain), [])

    def test_wrong_range_fails_closed(self):
        self.analysis["candidate_count_exact"] = str(CANDIDATES - 1)
        self.assertIn("analysis interval does not equal the exact Puzzle #71 interval",
                      verify_reports(self.analysis, self.benchmark, self.chain))

    def test_incorrect_projection_fails(self):
        self.benchmark["projection_using_best_measured_rate"]["expected_hit"]["years_365_25d"] *= 2
        self.assertIn("expected_hit 365.25-day-year projection is inconsistent",
                      verify_reports(self.analysis, self.benchmark, self.chain))

    def test_chain_scope_cannot_claim_key_search(self):
        self.chain["private_key_search_performed"] = True
        self.assertIn("chain monitor must explicitly state no private-key search was performed",
                      verify_reports(self.analysis, self.benchmark, self.chain))

if __name__ == "__main__":
    unittest.main()
