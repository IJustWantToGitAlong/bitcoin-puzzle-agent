import unittest

from scripts.toy_eisenstein_pair_unit_conversion import canonicalize_residue
from scripts.toy_eisenstein_structured_conversion import (
    EXHAUSTIVE_WIDTHS,
    RESOURCE_WIDTHS,
    build_report,
    reference_descriptor,
    resource_count,
    run_exhaustive_case,
)


class StructuredEisensteinConversionTests(unittest.TestCase):
    def test_reference_descriptor_matches_existing_canonicalizer(self):
        for width in EXHAUSTIVE_WIDTHS:
            modulus = 1 << width
            for a in range(modulus):
                for b in range(modulus):
                    self.assertEqual(
                        reference_descriptor((a, b), width),
                        canonicalize_residue((a, b), width),
                    )

    def test_exhaustive_maps_and_inverse_for_forced_measurement_outcomes(self):
        for width in EXHAUSTIVE_WIDTHS:
            for outcome in (0, 1):
                result = run_exhaustive_case(width, force_outcome=outcome)
                self.assertTrue(result["mapping_exact"])
                self.assertTrue(result["forward_relative_phase_absent"])
                self.assertTrue(result["inverse_restores_input"])
                self.assertTrue(result["inverse_relative_phase_absent"])
                self.assertTrue(result["all_internal_ancillas_clean"])

    def test_exhaustive_maps_and_inverse_for_seeded_common_measurements(self):
        for width in EXHAUSTIVE_WIDTHS:
            for seed in range(8):
                result = run_exhaustive_case(width, seed=seed)
                self.assertTrue(result["mapping_exact"])
                self.assertTrue(result["forward_relative_phase_absent"])
                self.assertTrue(result["inverse_restores_input"])
                self.assertTrue(result["inverse_relative_phase_absent"])
                self.assertTrue(result["all_internal_ancillas_clean"])

    def test_resource_frontier_reproduces_paper_w9_count(self):
        expected = [48, 88, 130, 172, 214, 256, 298, 340]
        actual = [
            resource_count(width)["both_directions_toffoli"]
            for width in RESOURCE_WIDTHS
        ]
        self.assertEqual(actual, expected)
        self.assertEqual(actual[-1], 340)

    def test_forward_and_inverse_have_equal_toffoli_counts(self):
        for width in RESOURCE_WIDTHS:
            result = resource_count(width)
            self.assertEqual(
                result["forward_toffoli"], result["inverse_toffoli"]
            )
            self.assertTrue(result["clean_round_trip"])

    def test_report_is_explicit_about_standalone_workspace_and_no_qpu(self):
        report = build_report()
        self.assertTrue(report["w9_toffoli_count_matches_paper"])
        self.assertTrue(report["simulator"]["not_a_general_statevector_simulator"])
        self.assertTrue(any(
            "Standalone peak qubits" in item for item in report["interpretation"]
        ))
        self.assertTrue(any("No physical QPU" in item for item in report["limitations"]))


if __name__ == "__main__":
    unittest.main()
