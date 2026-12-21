import json
import tempfile
import unittest
from pathlib import Path

from scripts.aggregate_address_check_benchmarks import (
    aggregate, EXPECTED_PUBKEY, EXPECTED_HASH160, EXPECTED_SCOPE,
)


def sample(rate=1000.0, checks=5000):
    return {
        "benchmark_scope": EXPECTED_SCOPE,
        "known_answer": {
            "scalar": "1 (public test vector only)",
            "compressed_public_key": EXPECTED_PUBKEY,
            "hash160": EXPECTED_HASH160,
            "passed": True,
        },
        "measurements": [{"workers": 1, "checks": checks,
                          "elapsed_seconds": 5.0, "checks_per_second": rate}],
        "host_cpu_count_reported": 2,
    }


class AggregateAddressCheckBenchmarkTests(unittest.TestCase):
    def test_sums_valid_independent_runner_rates_without_search_extrapolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "benchmark-shard-0.json").write_text(json.dumps(sample(1000, 5000)))
            (folder / "benchmark-shard-1.json").write_text(json.dumps(sample(1500, 7500)))
            report = aggregate(folder, 2)
        self.assertTrue(report["verification_passed"])
        self.assertEqual(report["shards_verified"], 2)
        self.assertEqual(report["total_fixed_vector_checks"], 12500)
        self.assertEqual(report["sum_of_independent_runner_rates_checks_per_second"], 2500)
        self.assertIn("not a key search", report["benchmark_scope"])
        self.assertNotIn("candidate_count_for_puzzle71", report)
        self.assertNotIn("illustrative_full_interval_years_365d", report)
        self.assertNotIn("illustrative_expected_hit_years_365d", report)

    def test_missing_shard_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "missing benchmark shard"):
                aggregate(Path(tmp), 1)

    def test_wrong_known_answer_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = sample()
            data["known_answer"]["hash160"] = "00" * 20
            (folder / "benchmark-shard-0.json").write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "known-answer validation failed"):
                aggregate(folder, 1)

    def test_multiworker_measurement_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = sample()
            data["measurements"].append({"workers": 4, "checks": 1,
                                         "elapsed_seconds": 1, "checks_per_second": 1})
            (folder / "benchmark-shard-0.json").write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "single-worker measurement"):
                aggregate(folder, 1)


if __name__ == "__main__":
    unittest.main()
