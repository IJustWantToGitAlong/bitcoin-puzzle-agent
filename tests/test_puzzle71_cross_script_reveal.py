import unittest

from scripts.puzzle71_cross_script_reveal import EXPECTED, HASH160_HEX, build_report, derive_related_addresses


def payload(address, spent=0, spent_sum=0, pending_spent=0, pending_spent_sum=0):
    return {
        "address": address,
        "chain_stats": {"funded_txo_count": 2, "funded_txo_sum": 100000, "spent_txo_count": spent, "spent_txo_sum": spent_sum, "tx_count": 2 + spent},
        "mempool_stats": {"funded_txo_count": 0, "funded_txo_sum": 0, "spent_txo_count": pending_spent, "spent_txo_sum": pending_spent_sum, "tx_count": pending_spent},
    }


class Puzzle71CrossScriptRevealTests(unittest.TestCase):
    def test_related_addresses_derive_from_same_hash160(self):
        self.assertEqual(len(bytes.fromhex(HASH160_HEX)), 20)
        self.assertEqual(derive_related_addresses(), EXPECTED)
        self.assertEqual(EXPECTED["p2wpkh"], "bc1q7m65x8f9h0mmzt52mkd0tc68t3z2pfdcxqn7de")
        self.assertEqual(EXPECTED["p2sh_p2wpkh"], "36rRUPzhHyrkyNq9PD2B8WpTikki459JRn")

    def test_all_checked_script_families_without_spends_is_not_global_proof(self):
        payloads = {key: payload(address) for key, address in EXPECTED.items()}
        report = build_report(payloads, checked_at="2026-11-25T00:00:00Z")
        self.assertEqual(report["status"], "ok")
        self.assertFalse(report["same_public_key_revealed_by_checked_script_families"])
        self.assertEqual(report["script_family_reveal_state"], "no_spend_seen_in_checked_script_families")
        self.assertIsNone(report["global_public_key_known"])
        self.assertIn("not_exhaustive", report["global_public_key_status"])

    def test_native_p2wpkh_confirmed_spend_reveals_same_key(self):
        payloads = {key: payload(address) for key, address in EXPECTED.items()}
        payloads["p2wpkh"] = payload(EXPECTED["p2wpkh"], spent=1, spent_sum=1000)
        report = build_report(payloads)
        self.assertTrue(report["same_public_key_revealed_by_checked_script_families"])
        self.assertEqual(report["per_address"]["p2wpkh"]["state"], "revealed_by_confirmed_spend")

    def test_nested_p2sh_p2wpkh_pending_spend_reveals_same_key(self):
        payloads = {key: payload(address) for key, address in EXPECTED.items()}
        payloads["p2sh_p2wpkh"] = payload(EXPECTED["p2sh_p2wpkh"], pending_spent=1, pending_spent_sum=1000)
        report = build_report(payloads)
        self.assertTrue(report["same_public_key_revealed_by_checked_script_families"])
        self.assertEqual(report["per_address"]["p2sh_p2wpkh"]["state"], "revealed_by_pending_spend")

    def test_missing_explorer_response_is_unknown_not_false(self):
        payloads = {key: payload(address) for key, address in EXPECTED.items()}
        payloads["p2sh_p2wpkh"] = TimeoutError("timeout")
        report = build_report(payloads)
        self.assertEqual(report["status"], "partial")
        self.assertIsNone(report["same_public_key_revealed_by_checked_script_families"])
        self.assertEqual(report["script_family_reveal_state"], "unknown_incomplete_script_family_data")

    def test_malformed_address_stats_are_unknown(self):
        payloads = {key: payload(address) for key, address in EXPECTED.items()}
        payloads["p2wpkh"]["address"] = "wrong"
        report = build_report(payloads)
        self.assertEqual(report["status"], "partial")
        self.assertIsNone(report["same_public_key_revealed_by_checked_script_families"])


if __name__ == "__main__":
    unittest.main()
