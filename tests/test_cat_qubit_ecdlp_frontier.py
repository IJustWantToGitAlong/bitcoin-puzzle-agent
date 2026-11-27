import unittest

from scripts.cat_qubit_ecdlp_frontier import (
    ECDLP,
    ERROR_CORRECTION_CYCLE_SECONDS,
    RSA,
    SECONDS_PER_YEAR,
    build_report,
)


class CatQubitEcdlpFrontierTests(unittest.TestCase):
    def test_published_ecdplp_resource_row(self):
        row = build_report()["secp256k1_ecdplp"]
        self.assertEqual(row["logical_qubits"], 1462)
        self.assertEqual(row["physical_cat_qubits"], 29588)
        self.assertEqual(row["shot_runtime_minutes_rounded"], 60)
        self.assertEqual(row["expected_shots"], 1.03)
        self.assertAlmostEqual(row["expected_total_runtime_minutes"], 61.8)
        self.assertAlmostEqual(row["toffoli_per_shot_approx"], 2 ** 25.8)

    def test_ecdplp_bit_flip_time_is_not_rsa_100_year_value(self):
        report = build_report()
        row = report["secp256k1_ecdplp"]
        derived = (
            ERROR_CORRECTION_CYCLE_SECONDS
            / (2 * ECDLP["max_bit_flip_probability_per_qubit_cycle"])
            / SECONDS_PER_YEAR
        )
        self.assertAlmostEqual(derived, 16.9, delta=0.1)
        self.assertAlmostEqual(
            row["derived_minimum_bit_flip_time_years_from_reported_pbf"],
            derived,
        )
        self.assertEqual(RSA["minimum_idle_bit_flip_time_years_reported"], 101)

    def test_rsa_mitigation_is_not_transferred_to_ecdplp(self):
        mitigation = build_report()["bit_flip_sensitivity"]["rsa_extra_layer_estimate"]
        self.assertEqual(mitigation["physical_cat_qubits_approx"], 45000)
        self.assertFalse(mitigation["ecdplp_extrapolation_performed"])
        self.assertEqual(mitigation["applies_to"], "RSA-2048 estimate only")

    def test_compilation_boundary_and_puzzle71_scope_are_explicit(self):
        report = build_report()
        self.assertTrue(
            report["rsa2048_reference"]["fully_compiled_to_physical_layout_and_schedule"]
        )
        self.assertIn("upper-bound/resource estimate", report["secp256k1_ecdplp"]["interpretation"])
        self.assertTrue(report["puzzle71_relevance"]["requires_public_curve_point"])
        self.assertFalse(report["puzzle71_relevance"]["directly_solves_puzzle71"])
        self.assertFalse(
            report["puzzle71_relevance"]["full_reversible_scalar_multiplication_plus_hash160_oracle_included"]
        )
        self.assertFalse(report["safety"]["physical_qpu_jobs_submitted"])


if __name__ == "__main__":
    unittest.main()
