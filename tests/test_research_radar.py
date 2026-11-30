import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "research_radar.py"
SPEC = importlib.util.spec_from_file_location("research_radar", MODULE_PATH)
radar = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(radar)

class ResearchRadarTests(unittest.TestCase):
    def test_normalize_crossref_record(self):
        record = {
            "title": ["A useful title"],
            "DOI": "10.1234/example",
            "author": [{"given": "Ada", "family": "Lovelace"}],
            "published-print": {"date-parts": [[2025, 4, 1]]},
            "container-title": ["Journal of Examples"],
            "type": "journal-article",
        }
        item = radar.normalize(record)
        self.assertEqual(item["title"], "A useful title")
        self.assertEqual(item["year"], "2025")
        self.assertEqual(item["authors"], "Ada Lovelace")
        self.assertEqual(item["url"], "https://doi.org/10.1234/example")

    def test_reject_missing_title_or_doi(self):
        self.assertIsNone(radar.normalize({"title": ["No DOI"]}))
        self.assertIsNone(radar.normalize({"DOI": "10.1234/x"}))

    def test_report_disclaims_novelty(self):
        report = radar.build_report([], [])
        self.assertIn("not a systematic review", report)
        self.assertIn("independent review", report)
        self.assertIn("Records found: 0", report)

if __name__ == "__main__":
    unittest.main()
