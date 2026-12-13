import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from distributed_shard_benchmark import digest_nonce, run_shard, shard_bounds, verify_results


class DistributedShardBenchmarkTests(unittest.TestCase):
    def test_twenty_shards_are_disjoint_and_cover_full_interval(self):
        shards, per_shard = 20, 100
        ranges = [shard_bounds(i, shards, per_shard) for i in range(shards)]
        self.assertEqual(ranges[0][0], 0)
        self.assertEqual(ranges[-1][1], shards * per_shard)
        for index, (start, end) in enumerate(ranges):
            self.assertEqual(start, index * per_shard)
            self.assertEqual(end, (index + 1) * per_shard)
        for left, right in zip(ranges, ranges[1:]):
            self.assertEqual(left[1], right[0])

    def test_shard_finds_only_known_synthetic_target(self):
        shards, per_shard = 4, 20
        results = [run_shard(i, shards, per_shard) for i in range(shards)]
        hits = [r["found"] for r in results if r["found"] is not None]
        expected_nonce = shards * per_shard - 1
        self.assertEqual(hits, [{"nonce": expected_nonce, "digest": digest_nonce(expected_nonce)}])
        self.assertTrue(all(r["checked"] == per_shard for r in results))

    def test_aggregator_independently_verifies_complete_results(self):
        shards, per_shard = 4, 30
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for i in range(shards):
                result = run_shard(i, shards, per_shard)
                (folder / f"shard-{i}.json").write_text(json.dumps(result), encoding="utf-8")
            aggregate = verify_results(folder, shards, per_shard)
            self.assertTrue(aggregate["verification_passed"])
            self.assertEqual(aggregate["total_candidates_checked"], shards * per_shard)
            self.assertEqual(aggregate["unique_verified_hits"], 1)

    def test_aggregator_rejects_missing_or_incomplete_shard(self):
        shards, per_shard = 2, 10
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            first = run_shard(0, shards, per_shard)
            first["checked"] -= 1
            (folder / "shard-0.json").write_text(json.dumps(first), encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_results(folder, shards, per_shard)

    def test_invalid_twenty_first_shard_index_rejected(self):
        with self.assertRaises(ValueError):
            shard_bounds(20, 20, 100)


if __name__ == "__main__":
    unittest.main()
