import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from puzzle71_analysis import (
    ADDRESS, END, EXPECTED_HASH160, START, build_report, decode_p2pkh, render_markdown
)


class Puzzle71AnalysisTests(unittest.TestCase):
    def test_address_base58check_and_hash160(self):
        self.assertEqual(decode_p2pkh(ADDRESS), EXPECTED_HASH160)

    def test_exact_inclusive_range(self):
        self.assertEqual(END - START + 1, 1 << 70)
        self.assertEqual(START, 1 << 70)
        self.assertEqual(END, (1 << 71) - 1)

    def test_markdown_closes_inline_code_for_large_counts(self):
        report = build_report()
        markdown = render_markdown(report)
        self.assertIn(f"- Exact candidate count: `{1 << 70} = 2^70`", markdown)
        self.assertIn(f"- Expected candidate checks under uniformity: `{1 << 69}.5` (exact; approximately `2^69`)", markdown)

    def test_report_classifies_address_only(self):
        report = build_report()
        self.assertTrue(report["base58check_valid"])
        self.assertEqual(report["search_class"], "address-only")
        self.assertEqual(report["expected_hash160_checks_under_uniform_key_assumption"], f"{1 << 69}.5")
        self.assertEqual(report["expected_hash160_checks_formula"], "(N+1)/2")


if __name__ == "__main__":
    unittest.main()
