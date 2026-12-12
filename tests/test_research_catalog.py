import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "research.py"
SPEC = importlib.util.spec_from_file_location("research", MODULE_PATH)
research = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(research)


class ResearchCatalogTests(unittest.TestCase):
    def test_parses_valid_catalog_with_utf8_bom(self):
        raw = (
            b"\xef\xbb\xbf"
            b"id,status,address\n"
            b"71,unsolved,1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU\n"
        )
        rows = research.parse_catalog(raw)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], "71")

    def test_rejects_duplicate_column_names(self):
        raw = b"id,status,address,address\n71,unsolved,a,b\n"
        with self.assertRaisesRegex(ValueError, "duplicate CSV column"):
            research.parse_catalog(raw)

    def test_rejects_extra_fields_in_record(self):
        raw = b"id,status,address\n71,unsolved,address,unexpected\n"
        with self.assertRaisesRegex(ValueError, "column count mismatch"):
            research.parse_catalog(raw)

    def test_rejects_missing_fields_in_record(self):
        raw = b"id,status,address\n71,unsolved\n"
        with self.assertRaisesRegex(ValueError, "column count mismatch"):
            research.parse_catalog(raw)

    def test_rejects_missing_required_columns(self):
        raw = b"id,status\n71,unsolved\n"
        with self.assertRaisesRegex(ValueError, "Unexpected CSV columns"):
            research.parse_catalog(raw)


if __name__ == "__main__":
    unittest.main()
