import sys
import tempfile
import unittest
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from secp256k1_fixed_vector_benchmark import G, point_add, scalar_mult, on_curve, bounds, run_shard, verify


class FixedVectorTests(unittest.TestCase):
    def test_standard_generator(self):
        self.assertTrue(on_curve(G))
        self.assertEqual(scalar_mult(1), G)

    def test_known_two_g(self):
        self.assertEqual(scalar_mult(2), (
            0xC6047F9441ED7D6D3045406E95C07CD85C778E4B8CEF3CA7ABAC09B95C709EE5,
            0x1AE168FEA63DC339A3C58419466CEAEEF7F632653266D0E1236431A950CFE52A
        ))

    def test_partition_and_aggregate(self):
        shards, per_shard = 4, 12
        self.assertEqual(bounds(0, shards, per_shard), (1, 13))
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for i in range(shards):
                (folder / f"secp-shard-{i}.json").write_text(json.dumps(run_shard(i, shards, per_shard)))
            result = verify(folder, shards, per_shard)
            self.assertTrue(result["verification_passed"])
            self.assertEqual(result["vectors_checked"], shards * per_shard)

    def test_invalid_shard(self):
        with self.assertRaises(ValueError):
            bounds(8, 8, 100)


if __name__ == "__main__":
    unittest.main()
