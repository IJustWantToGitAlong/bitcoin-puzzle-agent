import unittest

from scripts.unit_orbit_window import (
    SECP256K1_P, SECP256K1_LAMBDA, SECP256K1_N, build_report,
    enumerate_orbits, expected_histogram, find_beta, unit_orbit,
    verify_toy_curve, verify_secp256k1_endomorphism,
)


class UnitOrbitWindowTests(unittest.TestCase):
    def test_all_six_unit_orbits_match_formula_through_w9(self):
        for width in range(1, 10):
            with self.subTest(width=width):
                report = enumerate_orbits(width)
                self.assertTrue(report["matches_formula"])
                self.assertEqual(report["orbit_count"], (4**width - 4) // 6 + 2)
                self.assertEqual(report["expected_orbit_size_histogram"],
                                 {str(k): v for k, v in expected_histogram(width).items()})

    def test_paper_w8_and_w9_table_counts(self):
        self.assertEqual(enumerate_orbits(8)["orbit_count"], 10924)
        self.assertEqual(enumerate_orbits(9)["orbit_count"], 43692)

    def test_orbit_sizes_include_zero_exception_and_generic_case(self):
        modulus = 1 << 8
        self.assertEqual(len(unit_orbit((0, 0), modulus)), 1)
        self.assertEqual(len(unit_orbit((modulus // 2, 0), modulus)), 3)
        self.assertEqual(len(unit_orbit((1, 0), modulus)), 6)

    def test_secp256k1_cube_root_identity(self):
        beta = find_beta(SECP256K1_P)
        self.assertNotEqual(beta, 1)
        self.assertEqual(pow(beta, 3, SECP256K1_P), 1)
        self.assertEqual((beta * beta + beta + 1) % SECP256K1_P, 0)

    def test_six_maps_preserve_group_law_on_toy_curves(self):
        for p in (7, 13, 19, 31):
            with self.subTest(p=p):
                result = verify_toy_curve(p)
                self.assertTrue(result["all_maps_are_group_automorphisms"])
                self.assertEqual(result["automorphisms_checked"], 6)
                self.assertEqual(result["distinct_maps"], 6)

    def test_six_curve_units_match_public_glv_eigenvalues_on_generator(self):
        result = verify_secp256k1_endomorphism()
        self.assertEqual((SECP256K1_LAMBDA**2 + SECP256K1_LAMBDA + 1) % SECP256K1_N, 0)
        self.assertEqual(result["six_unit_images_checked"], 6)
        self.assertTrue(result["all_six_images_match_public_scalar_eigenvalues"])
    def test_report_distinguishes_table_compression_from_gate_savings(self):
        report = build_report()
        self.assertEqual(report["paper_window_counts"]["W8_orbits"], 10924)
        self.assertGreater(report["paper_window_counts"]["W8_unit_orbit_table_reduction_vs_signed_percent"], 66)
        self.assertIn("not gate reduction", report["paper_window_counts"]["warning"])
        self.assertFalse(report["safety"]["private_key_or_candidate_scalar_search_performed"])


if __name__ == "__main__":
    unittest.main()
