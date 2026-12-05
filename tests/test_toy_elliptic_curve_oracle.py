import unittest

from scripts.toy_elliptic_curve_oracle import (
    ANCILLA_WIRES,
    OUTPUT_WIRES,
    U_WIRES,
    V_WIRES,
    apply_circuit,
    build_oracle,
    build_report,
    group_coordinate,
    oracle_value,
    read_register,
)


class ToyEllipticCurveOracleTests(unittest.TestCase):
    def test_known_group_relation(self) -> None:
        self.assertEqual(group_coordinate(1, 0), 1)
        self.assertEqual(group_coordinate(0, 1), 3)
        self.assertEqual(group_coordinate(1, 1), 4)
        self.assertEqual(group_coordinate(2, 2), 1)

    def test_reversible_lookup_matches_all_basis_states_and_uncomputes(self) -> None:
        gates = build_oracle()
        for u in range(8):
            for v in range(8):
                for output in range(8):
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

    def test_report_is_explicit_about_lookup_scope(self) -> None:
        report = build_report()
        self.assertEqual(report["verification"]["basis_cases_checked"], 512)
        self.assertTrue(report["verification"]["all_outputs_match_group_coordinate_oracle"])
        self.assertTrue(report["verification"]["all_clean_ancillas_restored"])
        self.assertIn("not affine point-addition arithmetic", report["classification"])
        self.assertTrue(report["oracle"]["classical_lookup_precomputation"])
        self.assertIn("does not discover the discrete logarithm", " ".join(report["limitations"]))


if __name__ == "__main__":
    unittest.main()
