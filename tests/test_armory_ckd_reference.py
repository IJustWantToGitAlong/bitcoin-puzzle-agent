import unittest

from scripts.armory_ckd_reference import (
    ROOT_PRIVATE,
    ROOT_CHAIN,
    derive_private_child,
    derive_public_child,
    point_multiply,
    serialize_compressed,
    verify_published_vectors,
)


class ArmoryCKDReferenceTests(unittest.TestCase):
    def test_all_thirteen_published_private_and_chain_vectors(self):
        report = verify_published_vectors()
        self.assertEqual(report["published_paths_verified"], 13)
        self.assertTrue(report["all_private_scalars_and_chain_codes_match"])
        self.assertTrue(report["all_private_public_paths_agree"])

    def test_first_child_known_answer(self):
        child, chain = derive_private_child(ROOT_PRIVATE, ROOT_CHAIN, 0)
        self.assertEqual(
            child.to_bytes(32, "big").hex(),
            "c677f7e86462f30d22eaf35798206c5df65080e9b80378232896a06f24350e7e",
        )
        self.assertEqual(
            chain.hex(),
            "38f8418a58c4519cbc652d41cbaf29a069b52a0e0825474a3b1b70628854c1fb",
        )

    def test_public_child_derivation_matches_private_child(self):
        parent_public = point_multiply(ROOT_PRIVATE)
        child_private, child_chain = derive_private_child(ROOT_PRIVATE, ROOT_CHAIN, 0)
        child_public, public_chain = derive_public_child(parent_public, ROOT_CHAIN, 0)
        self.assertEqual(child_public, point_multiply(child_private))
        self.assertEqual(public_chain, child_chain)
        self.assertEqual(
            serialize_compressed(child_public).hex(),
            "035acb1286d1f1a236418166739a20ba8e64a5ff3d7a5d5bb926c079b1b57c47fb",
        )


if __name__ == "__main__":
    unittest.main()
