import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from odd_signed_window_recode import recode_odd_window, recode_centered_signed_window, build_report


class OddWindowTests(unittest.TestCase):
    def test_bijective_signed_odd_encoding_for_small_windows(self):
        for width in range(1, 9):
            codes = set()
            digits = set()
            for value in range(1 << width):
                result = recode_odd_window(value, width)
                codes.add((result["sign"], result["address"]))
                digits.add(result["digit"])
                self.assertEqual(result["digit"], 2 * result["centered"] + 1)
                self.assertEqual(abs(result["digit"]) % 2, 1)
            self.assertEqual(len(codes), 1 << width)
            self.assertEqual(len(digits), 1 << width)
            self.assertEqual(min(digits), -(1 << width) + 1)
            self.assertEqual(max(digits), (1 << width) - 1)

    def test_centered_signed_half_table_encoding(self):
        for width in range(1, 9):
            codes = set()
            decoded = set()
            half = 1 << (width - 1)
            for value in range(1 << width):
                result = recode_centered_signed_window(value, width)
                codes.add((result["sign"], result["address"], result["zero"]))
                decoded.add(result["centered"])
                self.assertEqual(result["address"] < half, True)
                self.assertEqual(result["zero"], result["centered"] == 0)
                self.assertEqual(result["magnitude"], abs(result["centered"]))
            self.assertEqual(len(codes), 1 << width)
            self.assertEqual(decoded, set(range(-half, half)))

    def test_all_16_bit_windows_and_toy_translation(self):
        report = build_report(16)
        self.assertEqual(report["windows_tested"], 65536)
        self.assertEqual(report["distinct_sign_address_pairs"], 65536)
        self.assertEqual(report["fixed_translation_identity_checks"], 65536)
        self.assertEqual(report["centered_signed_half_table"]["fixed_offset_identity_checks"], 65536)
        self.assertEqual(report["centered_signed_half_table"]["distinct_sign_address_zero_codes"], 65536)
        self.assertEqual(report["centered_signed_half_table"]["signed_half_table_entries"], 32768)
        self.assertTrue(report["all_digits_odd"])
        self.assertTrue(report["all_encodings_unique"])

    def test_rejects_invalid_input(self):
        for value, width in ((True, 4), (-1, 4), (16, 4), (2, 0), (1, True), (1, 1.5)):
            with self.assertRaises(ValueError):
                recode_odd_window(value, width)


if __name__ == "__main__":
    unittest.main()
