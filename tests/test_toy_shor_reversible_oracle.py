import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from toy_shor_reversible_oracle import (
    A_WIRES,
    ANCILLA_WIRES,
    B_WIRES,
    OUTPUT_WIRES,
    controlled_multiplier_permutation,
    apply_circuit,
    build_oracle,
    build_report,
    multiplier_constants,
    oracle_value,
    register_value,
    synthesize_permutation,
)


class ToyShorReversibleOracleTests(unittest.TestCase):
    def test_controlled_multiplier_permutations_are_exact_on_all_64_states(self):
        for item in multiplier_constants():
            permutation = controlled_multiplier_permutation(item["constant"])
            self.assertEqual(sorted(permutation), list(range(64)))
            gates = synthesize_permutation(permutation, 6, [6, 7, 8])
            for state in range(64):
                with self.subTest(constant=item["constant"], state=state):
                    self.assertEqual(apply_circuit(state, gates), permutation[state])

    def test_full_oracle_matches_all_distinct_exponent_pairs_and_uncomputes(self):
        gates, components = build_oracle()
        self.assertEqual(len(components), 8)
        for a in range(16):
            for b in range(16):
                initial = a | (b << 8) | (1 << OUTPUT_WIRES[0])
                transformed = apply_circuit(initial, gates)
                self.assertEqual(register_value(transformed, A_WIRES + B_WIRES), a | (b << 8))
                self.assertEqual(register_value(transformed, OUTPUT_WIRES), oracle_value(a, b))
                self.assertEqual(register_value(transformed, ANCILLA_WIRES), 0)
                self.assertEqual(apply_circuit(transformed, list(reversed(gates))), initial)

    def test_in_place_multiplication_works_for_non_one_valid_output(self):
        gates, _ = build_oracle()
        a, b, output = 11, 6, 2
        initial = a | (b << 8) | (output << 16)
        result = apply_circuit(initial, gates)
        self.assertEqual(register_value(result, OUTPUT_WIRES), oracle_value(a, b, output))
        self.assertEqual(register_value(result, ANCILLA_WIRES), 0)

    def test_resource_report_and_scope_labels(self):
        report = build_report()
        self.assertEqual(report["gate_counts"]["x"], 1888)
        self.assertEqual(report["gate_counts"]["toffoli"], 2226)
        self.assertEqual(report["gate_counts"]["total_listed_gates"], 4114)
        self.assertEqual(report["gate_counts"]["asap_depth_all_to_all_upper_bound"], 2454)
        self.assertFalse(report["gate_counts"]["depth_is_optimized_or_hardware_measured"])
        self.assertIn("all-to-all connectivity", report["gate_counts"]["depth_model"])
        self.assertEqual(report["registers"]["total_logical_qubits"], 24)
        self.assertEqual(report["verification"]["distinct_exponent_pairs_checked"], 256)
        self.assertTrue(report["verification"]["all_outputs_match_classical_modular_exponentiation"])
        self.assertTrue(report["verification"]["all_clean_ancillas_restored"])
        self.assertFalse(report["safety"]["physical_qpu_jobs_submitted"])
        self.assertIn("not a full Shor circuit", report["classification"])
        self.assertIn("not optimized, routed, or hardware depth", " ".join(report["limitations"]))
        self.assertNotIn("no depth", " ".join(report["limitations"]))

    def test_direct_script_execution_writes_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "oracle.json"
            script = Path(__file__).resolve().parents[1] / "scripts" / "toy_shor_reversible_oracle.py"
            completed = subprocess.run(
                [sys.executable, str(script), "--output", str(output)],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["gate_counts"]["toffoli"], 2226)


if __name__ == "__main__":
    unittest.main()
