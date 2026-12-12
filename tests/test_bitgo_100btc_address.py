import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from bitgo_100btc_address import ADDRESS, build_report, decode_segwit_address


class BitGo100BtcAddressTests(unittest.TestCase):
    def test_published_address_decodes_as_mainnet_p2wsh(self):
        report = decode_segwit_address(ADDRESS)
        self.assertTrue(report["checksum_valid"])
        self.assertEqual(report["network"], "bitcoin-mainnet")
        self.assertEqual(report["witness_version"], 0)
        self.assertEqual(report["witness_program_bytes"], 32)
        self.assertEqual(report["address_type"], "P2WSH (SegWit v0, 32-byte witness program)")
        self.assertEqual(report["script_pubkey_hex"][:4], "0020")

    def test_report_does_not_claim_multisig_policy_is_known(self):
        report = build_report()
        self.assertIn("actual witness script is not derivable", " ".join(report["scope"]))
        self.assertIn("does not reveal the witness script", report["interpretation"])

    def test_checksum_tampering_is_rejected(self):
        damaged = ADDRESS[:-1] + ("q" if ADDRESS[-1] != "q" else "p")
        with self.assertRaisesRegex(ValueError, "checksum"):
            decode_segwit_address(damaged)

    def test_mixed_case_is_rejected(self):
        mixed = ADDRESS[:3].upper() + ADDRESS[3:]
        with self.assertRaisesRegex(ValueError, "Mixed-case"):
            decode_segwit_address(mixed)

    def test_changing_network_prefix_without_recomputing_checksum_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "checksum"):
            decode_segwit_address("tb" + ADDRESS[2:])


if __name__ == "__main__":
    unittest.main()
