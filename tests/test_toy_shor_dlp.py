import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from toy_shor_dlp import (
    enumerate_measured_coset,
    inverse_qft2_probabilities,
    modular_dlp_oracle,
    multiplicative_order,
    recover_log_from_samples,
    simulate_toy_shor_dlp,
)


class ToyShorDlpTests(unittest.TestCase):
    def test_group_order_and_oracle_period_lattice(self):
        self.assertEqual(multiplicative_order(3, 17), 16)
        for a, b in ((0, 0), (7, 12), (255, 89)):
            value = modular_dlp_oracle(a, b, 3, 5, 17)
            self.assertEqual(modular_dlp_oracle(a + 16, b, 3, 5, 17), value)
            self.assertEqual(modular_dlp_oracle(a + 5, b + 1, 3, 5, 17), value)

    def test_measured_coset_and_exact_fourier_peaks(self):
        q = 64
        coset = enumerate_measured_coset(3, 5, 17, q, 1)
        self.assertEqual(len(coset), q * q // 16)
        probabilities = inverse_qft2_probabilities(coset, q)
        self.assertAlmostEqual(sum(probabilities), 1.0, places=10)
        peaks = [(i // q, i % q, p) for i, p in enumerate(probabilities) if p > 1e-12]
        self.assertEqual(len(peaks), 16)
        for first, second, probability in peaks:
            self.assertEqual(first % 4, 0)
            self.assertEqual((first * 5 + second) % q, 0)
            self.assertAlmostEqual(probability, 1 / 16, places=10)

    def test_modular_inverse_postprocessing_without_candidate_search(self):
        recovered, valid = recover_log_from_samples([(176, 144), (192, 64)], 256, 16)
        self.assertEqual(recovered, 5)
        self.assertEqual(valid, [5])
        no_info, values = recover_log_from_samples([(192, 64)], 256, 16)
        self.assertIsNone(no_info)
        self.assertEqual(values, [])
        inconsistent, values = recover_log_from_samples([(16, 176), (16, 144)], 256, 16)
        self.assertIsNone(inconsistent)
        self.assertEqual(values, [5, 7])

    def test_full_exact_fourier_sampling_recovers_toy_log(self):
        report = simulate_toy_shor_dlp(q=256, shots=8, seed=20261128)
        algorithm = report["algorithm"]
        self.assertEqual(algorithm["recovered_toy_logarithm"], 5)
        self.assertEqual(algorithm["fourier_peak_count"], 16)
        self.assertEqual(algorithm["measured_coset_size"], 4096)
        self.assertEqual(algorithm["total_state_register_qubits"], 21)
        self.assertTrue(report["verification"]["probability_mass_normalized"])
        self.assertTrue(report["verification"]["all_peaks_satisfy_period_lattice"])
        self.assertTrue(report["verification"]["toy_logarithm_recovered_without_candidate_search"])
        self.assertTrue(report["verification"]["classical_verification"])
        self.assertFalse(report["safety"]["real_cryptographic_private_key_or_candidate_scalar_search_performed"])

    def test_invalid_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            multiplicative_order(3, 15)
        with self.assertRaises(ValueError):
            simulate_toy_shor_dlp(q=128)
        with self.assertRaises(ValueError):
            simulate_toy_shor_dlp(known_logarithm=16)
        with self.assertRaises(ValueError):
            recover_log_from_samples([(64, 1)], 64, 16)

    def test_direct_script_execution_writes_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "toy_shor.json"
            script = Path(__file__).resolve().parents[1] / "scripts" / "toy_shor_dlp.py"
            completed = subprocess.run(
                [sys.executable, str(script), "--output", str(output)],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["algorithm"]["recovered_toy_logarithm"], 5)


if __name__ == "__main__":
    unittest.main()
