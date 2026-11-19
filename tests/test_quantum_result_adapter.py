import unittest

from scripts.quantum_result_adapter import normalize_ibm_tomography, validate_schema


class QuantumResultAdapterTests(unittest.TestCase):
    def setUp(self):
        bases = [a + b for a in "XYZ" for b in "XYZ"]
        self.report = {
            "backend": "ibm_kingston", "shots_per_circuit": 100, "repetitions": 2,
            "order_seed": 123, "created_utc": "2026-11-19T00:00:00+00:00",
            "backend_operational": True, "measurement_bases": bases,
            "circuits_per_repetition": 21, "total_shots": 4200,
            "mean_raw_fidelity": 0.95, "raw_fidelity_95pct_t_confidence_interval": [0.94, 0.96],
            "mean_readout_corrected_fidelity": 1.01,
            "readout_corrected_fidelity_95pct_t_confidence_interval": [0.99, 1.03],
            "mean_mle_fidelity": 0.98, "mle_fidelity_95pct_t_confidence_interval": [0.97, 0.99],
            "all_mle_optimizers_converged": True, "runs": [],
        }
        for rep in (1, 2):
            tom = {basis: [10, 20, 30, 40] for basis in bases}
            cal = {f"q{q}_{basis}_{bit}": [90, 10] if bit == 0 else [10, 90]
                   for q in (0, 1) for basis in "XYZ" for bit in (0, 1)}
            self.report["runs"].append({
                "repetition": rep, "job_id": f"test-job-{rep}",
                "tomography_counts_q1q0": tom, "calibration_counts_observed0_1": cal,
            })

    def test_normalized_data_validates_and_preserves_counts(self):
        normalized = normalize_ibm_tomography(self.report, source_commit="abc123")
        validate_schema(normalized, "schemas/quantum-experiment-result.schema.json")
        self.assertTrue(normalized["device"]["is_physical"])
        self.assertEqual(normalized["execution"]["job_ids"], ["test-job-1", "test-job-2"])
        self.assertEqual(len(normalized["results"]["raw_counts"]), 42)
        first = normalized["results"]["raw_counts"][0]
        self.assertEqual(sum(first["counts"].values()), 100)
        self.assertEqual(normalized["results"]["metrics"][0]["confidence_interval"], [0.94, 0.96])

    def test_bootstrap_metrics_included(self):
        bootstrap = {
            "bootstrap_samples_requested": 400, "bootstrap_samples_successful": 400, "seed": 9,
            "point_estimate_from_pooled_counts": {
                "bell_phi_plus_fidelity": 0.99, "purity": 0.98, "concurrence": 0.97,
                "negativity": 0.49, "minimum_density_eigenvalue": 0.0001,
            },
            "percentile_95pct_confidence_intervals": {
                "bell_phi_plus_fidelity": [0.98, 0.995], "purity": [0.96, 0.99],
                "concurrence": [0.95, 0.98], "negativity": [0.48, 0.5],
                "minimum_density_eigenvalue": [0.0, 0.001],
            },
        }
        normalized = normalize_ibm_tomography(self.report, bootstrap)
        validate_schema(normalized, "schemas/quantum-experiment-result.schema.json")
        self.assertEqual(normalized["results"]["summary"]["bootstrap_samples_successful"], 400)
        self.assertEqual(len(normalized["results"]["metrics"]), 8)

    def test_missing_runs_rejected(self):
        with self.assertRaises(ValueError):
            normalize_ibm_tomography({"backend": "ibm_kingston", "runs": []})


if __name__ == "__main__":
    unittest.main()
