import unittest

from scripts.toy_elliptic_curve_affine_oracle import (
    ANCILLA_WIRES,
    OUTPUT_WIRES,
    U_WIRES,
    V_WIRES,
    apply_circuit,
    build_oracle,
    build_report,
    encode_point,
    oracle_point,
    oracle_value,
    read_register,
)


class ToyEllipticCurveAffineOracleTests(unittest.TestCase):
    def test_known_public_point_and_infinity_encoding(self) -> None:
        self.assertEqual(oracle_point(0, 1), (16, 6))
        self.assertEqual(encode_point(None), 1 << 10)
        self.assertEqual(encode_point((16, 6)), 16 | (6 << 5))

    def test_reversible_affine_output_lookup(self) -> None:
        gates = build_oracle()
        patterns = (0, 1, 0x155, 0x2AA, 0x555, 0x7FF)
        for u in range(8):
            for v in range(8):
                for output in patterns:
                    initial = u | (v << 3) | (output << 6)
                    transformed = apply_circuit(initial, gates)
                    self.assertEqual(read_register(transformed, U_WIRES), u)
                    self.assertEqual(read_register(transformed, V_WIRES), v)
                    self.assertEqual(
                        read_register(transformed, OUTPUT_WIRES),
                        oracle_value(u, v, output),
                    )
                    self.assertEqual(read_register(transformed, ANCILLA_WIRES), 0)
                    self.assertEqual(
                        apply_circuit(transformed, list(reversed(gates))), initial
                    )

    def test_report_scope_and_verification(self) -> None:
        report = build_report()
        checks = report["verification"]
        self.assertEqual(checks["basis_cases_checked"], 384)
        self.assertTrue(checks["all_outputs_match_classical_affine_point_table"])
        self.assertTrue(checks["all_clean_ancillas_restored"])
        self.assertTrue(checks["all_64_lookup_entries_cover_valid_affine_points_or_infinity"])
        self.assertIn("not reversible affine point arithmetic", report["classification"])
        self.assertIn("does not calculate point addition", " ".join(report["limitations"]))


if __name__ == "__main__":
    unittest.main()
