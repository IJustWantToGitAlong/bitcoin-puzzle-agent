import unittest

from scripts.armory_legacy_chain_reference import (
    derive_chain_code,
    derive_private_sequence,
    derive_public_sequence,
    point_multiply,
    serialize_compressed,
    verify_reference_vectors,
)


class ArmoryLegacyChainReferenceTests(unittest.TestCase):
    def test_root_chain_code_known_answer(self):
        root = (1).to_bytes(32, "big")
        self.assertEqual(
            derive_chain_code(root).hex(),
            "4ec6361794116fabc362a0506f7a3ae2502412c9a51431458c19a030587903e4",
        )

    def test_three_sequential_children_known_answer(self):
        report = verify_reference_vectors()
        self.assertEqual(report["child_count"], 3)
        self.assertTrue(report["private_public_sequence_matches"])
        self.assertEqual(
            report["sequence"][1]["private_scalar"],
            "f6a6c37001ed6c5801742568526160cd7970e652db2dbac8a61833a36e5816bb",
        )
        self.assertEqual(
            report["sequence"][1]["compressed_public_key"],
            "0238600549b2b4cadae8771e93f1d78c4cc9e49ffd036dc7910e884b8a3883ccfb",
        )

    def test_public_only_chain_matches_private_chain(self):
        root_private = 1
        chain = derive_chain_code(root_private.to_bytes(32, "big"))
        private = derive_private_sequence(root_private, chain, 3)
        public = derive_public_sequence(point_multiply(root_private), chain, 3)
        self.assertEqual(
            [point_multiply(value) for value in private],
            public,
        )
        self.assertEqual(
            serialize_compressed(public[3]).hex(),
            "03314884ba8e946516259b0f498e9d53bb3a2cd3c0ee1bca61bb75e33ca30f7e89",
        )


if __name__ == "__main__":
    unittest.main()
