import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from verify_puzzle71_reports import verify_reports, ADDRESS, HASH160, START, END, CANDIDATES, PUBLIC_VECTOR


class Puzzle71ReportConsistencyTests(unittest.TestCase):
    def setUp(self):
        self.analysis = {
            "puzzle_id": 71, "address": ADDRESS, "hash160": HASH160,
            "published_hash160_matches": True,
            "range_start_hex": hex(START), "range_end_hex": hex(END),
            "candidate_count_exact": str(CANDIDATES),
            "expected_hash160_checks_under_uniform_key_assumption": f"{CANDIDATES // 2}.5",
        }
        rate_one, rate_four = 50_000.0, 100_000.0
        expected = (CANDIDATES + 1) / 2
        year = 365.25 * 86400
        self.benchmark = {
            "benchmark_scope": "fixed scalar=1 known-answer repetition; not a key search",
            "known_answer": {**PUBLIC_VECTOR, "passed": True},
            "measurements": [
                {"workers": 1, "elapsed_seconds": 2.0, "checks": 100_000, "checks_per_second": rate_one},
                {"workers": 4, "elapsed_seconds": 2.0, "checks": 200_000, "checks_per_second": rate_four},
            ],
            "parallel_speedup": rate_four / rate_one,
            "puzzle71_candidate_count": str(CANDIDATES),
            "expected_checks_under_uniform_key_assumption": f"{CANDIDATES // 2}.5",
            "projection_using_best_measured_rate": {
                "rate_checks_per_second": rate_four,
                "full_interval": {"seconds": CANDIDATES / rate_four, "years_365_25d": CANDIDATES / rate_four / year},
                "expected_hit": {"seconds": expected / rate_four, "years_365_25d": expected / rate_four / year},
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
        self.assertIn("expected_hit projection is inconsistent with the best measured rate",
                      verify_reports(self.analysis, self.benchmark, self.chain))

    def test_chain_scope_cannot_claim_key_search(self):
        self.chain["private_key_search_performed"] = True
        self.assertIn("chain monitor must explicitly state no private-key search was performed",
                      verify_reports(self.analysis, self.benchmark, self.chain))

    def test_known_answer_vector_is_fixed(self):
        self.benchmark["known_answer"]["hash160"] = "00" * 20
        self.assertIn("benchmark known-answer vector does not match the fixed public scalar=1 vector",
                      verify_reports(self.analysis, self.benchmark, self.chain))

    def test_projection_cannot_inflate_measured_rate(self):
        self.benchmark["projection_using_best_measured_rate"]["rate_checks_per_second"] *= 10
        self.assertIn("projection rate is not the best measured checks-per-second rate",
                      verify_reports(self.analysis, self.benchmark, self.chain))

    def test_measurement_rate_must_match_elapsed_and_checks(self):
        self.benchmark["measurements"][0]["checks_per_second"] *= 10
        self.assertIn("benchmark measurement 0 rate does not match checks/elapsed",
                      verify_reports(self.analysis, self.benchmark, self.chain))

    def test_parallel_speedup_must_match_measurements(self):
        self.benchmark["parallel_speedup"] = 99.0
        self.assertIn("parallel speedup is inconsistent with the one-worker/four-worker measurements",
                      verify_reports(self.analysis, self.benchmark, self.chain))


if __name__ == "__main__":
    unittest.main()
