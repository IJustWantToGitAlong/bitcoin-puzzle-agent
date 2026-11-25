import unittest

from scripts.puzzle71_chain_status import ADDRESS, build_report, unavailable_report


def payload(chain_spent_count=0, chain_spent_sum=0, mempool_spent_count=0, mempool_spent_sum=0):
    return {
        "address": ADDRESS,
        "chain_stats": {
            "funded_txo_count": 73,
            "funded_txo_sum": 710196696,
            "spent_txo_count": chain_spent_count,
            "spent_txo_sum": chain_spent_sum,
            "tx_count": 73 + chain_spent_count,
        },
        "mempool_stats": {
            "funded_txo_count": 0,
            "funded_txo_sum": 0,
            "spent_txo_count": mempool_spent_count,
            "spent_txo_sum": mempool_spent_sum,
            "tx_count": mempool_spent_count,
        },
    }


class Puzzle71ChainStatusTests(unittest.TestCase):
    def test_no_spends_means_public_key_not_yet_revealed(self):
        report = build_report(payload(), checked_at="2026-11-25T00:00:00Z")
        self.assertEqual(report["status"], "ok")
        self.assertEqual(report["confirmed_balance_sats"], 710196696)
        self.assertEqual(report["confirmed_balance_btc"], "7.10196696")
        self.assertFalse(report["address_spend_reveals_public_key"])
        self.assertEqual(report["address_spend_reveal_state"], "no_spend_seen")
        self.assertIsNone(report["global_public_key_known"])
        self.assertEqual(report["global_public_key_status"], "not_assessed")

    def test_confirmed_spend_reveals_public_key(self):
        report = build_report(payload(chain_spent_count=1, chain_spent_sum=1000))
        self.assertTrue(report["address_spend_reveals_public_key"])
        self.assertEqual(report["address_spend_reveal_state"], "revealed_by_confirmed_spend")
        self.assertEqual(report["confirmed_balance_sats"], 710195696)

    def test_pending_spend_is_also_a_reveal(self):
        report = build_report(payload(mempool_spent_count=1, mempool_spent_sum=1000))
        self.assertTrue(report["address_spend_reveals_public_key"])
        self.assertEqual(report["address_spend_reveal_state"], "revealed_by_pending_spend")

    def test_wrong_address_is_rejected(self):
        data = payload()
        data["address"] = "1WrongAddress"
        with self.assertRaises(ValueError):
            build_report(data)

    def test_inconsistent_spend_totals_are_rejected(self):
        data = payload(chain_spent_count=74, chain_spent_sum=0)
        with self.assertRaises(ValueError):
            build_report(data)

    def test_unavailable_explorer_is_unknown_not_hidden(self):
        report = unavailable_report(TimeoutError("timeout"), checked_at="2026-11-25T00:00:00Z")
        self.assertEqual(report["status"], "unavailable")
        self.assertIsNone(report["address_spend_reveals_public_key"])
        self.assertEqual(report["address_spend_reveal_state"], "unknown")
        self.assertEqual(report["global_public_key_status"], "not_assessed")
        self.assertFalse(report["private_key_search_performed"])


if __name__ == "__main__":
    unittest.main()
