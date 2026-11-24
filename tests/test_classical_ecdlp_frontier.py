import unittest
from decimal import Decimal

from scripts.classical_ecdlp_frontier import (
    FREE_SCHEDULE_THRESHOLD,
    PAPER_SCHEDULE_THRESHOLD,
    SECP256K1_P,
    build_report,
)


class ClassicalECDLPFrontierTests(unittest.TestCase):
    def test_secp256k1_field_prime_is_256_bit(self):
        self.assertEqual(SECP256K1_P.bit_length(), 256)

    def test_loglog_field_size_is_eight_to_high_precision(self):
        metric = Decimal(build_report()["secp256k1"]["log2_log2_p"])
        self.assertLess(abs(metric - Decimal(8)), Decimal("1e-60"))

    def test_free_schedule_is_millions_of_times_beyond_curve_metric(self):
        report = build_report()
        ratio = Decimal(
            report["published_crossover"]["free_schedule_threshold_over_secp256k1_metric"]
        )
        self.assertEqual(ratio, Decimal("5465000.000000"))
        self.assertEqual(FREE_SCHEDULE_THRESHOLD, 43_720_000)

    def test_paper_schedule_threshold_is_distinct(self):
        report = build_report()
        ratio = Decimal(
            report["published_crossover"]["paper_schedule_threshold_over_secp256k1_metric"]
        )
        self.assertEqual(ratio, Decimal("7865000.000000"))
        self.assertEqual(PAPER_SCHEDULE_THRESHOLD, 62_920_000)

    def test_address_only_scope_is_not_misrepresented(self):
        relevance = build_report()["puzzle_71_relevance"]
        self.assertFalse(relevance["directly_applicable_to_current_target"])
        self.assertTrue(relevance["public_point_required"])
        self.assertFalse(relevance["private_key_search_performed"])


if __name__ == "__main__":
    unittest.main()
