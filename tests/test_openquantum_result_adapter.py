import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from portable_bell_qasm import build_portable_bell_circuits
from openquantum_result_adapter import canonicalize_counts, normalize_openquantum_counts
from quantum_result_adapter import validate_schema


class OpenQuantumResultAdapterTests(unittest.TestCase):
    def setUp(self):
        self.manifest = build_portable_bell_circuits()
        self.jobs = []
        for rep in (1, 2):
            for circuit in self.manifest["circuits"]:
                width = len(circuit["qubits_measured"])
                counts = {"0" * width: 512}
                self.jobs.append({
                    "circuit_id": circuit["circuit_id"],
                    "repetition": rep,
                    "job_id": f"job-{rep}-{circuit['circuit_id']}",
                    "counts": counts,
                })
        self.input = {
            "jobs": self.jobs,
            "started_at": "2026-11-21T18:00:00+00:00",
            "completed_at": "2026-11-21T18:05:00+00:00",
        }

    def test_normalizes_two_complete_repetitions_and_schema_validates(self):
        result = normalize_openquantum_counts(
            self.input, self.manifest, "aqt:ibex-q1", 512,
            execution_type="hardware", is_physical=True,
            technology="trapped-ion", source_commit="abc123",
        )
        validate_schema(result, "schemas/quantum-experiment-result.schema.json")
        self.assertTrue(result["device"]["is_physical"])
        self.assertIsNone(result["device"]["qubit_count"])
        self.assertEqual(result["experiment"]["repetitions"], 2)
        self.assertEqual(result["experiment"]["circuits_per_repetition"], 21)
        self.assertEqual(result["experiment"]["total_shots"], 21 * 2 * 512)
        self.assertEqual(len(result["results"]["raw_counts"]), 42)
        self.assertEqual(len(result["execution"]["job_ids"]), 42)
        tomography_record = next(r for r in result["results"]["raw_counts"] if r["role"] == "measurement")
        calibration_record = next(r for r in result["results"]["raw_counts"] if r["role"] == "calibration")
        self.assertNotIn("prepared_bit", tomography_record)
        self.assertIn(calibration_record["prepared_bit"], (0, 1))
        self.assertEqual(result["results"]["metrics"], [])
        self.assertTrue(result["results"]["summary"]["tomography_metrics_pending"])

    def test_provider_bit_order_is_preserved_and_logical_counts_are_canonical(self):
        changed = json.loads(json.dumps(self.input))
        tomo = next(j for j in changed["jobs"] if j["circuit_id"] == "tomo_zz" and j["repetition"] == 1)
        tomo["counts"] = {"10": 512}
        cal = next(j for j in changed["jobs"] if j["circuit_id"] == "cal_q1_z_0" and j["repetition"] == 1)
        cal["counts"] = {"1": 512}
        result = normalize_openquantum_counts(
            changed, self.manifest, "aqt:ibex-q1", 512,
            execution_type="hardware", is_physical=True,
        )
        tomography_record = next(r for r in result["results"]["raw_counts"] if r["circuit_id"] == "tomo_zz" and r["repetition"] == 1)
        self.assertEqual(tomography_record["counts"], {"10": 512})
        self.assertEqual(tomography_record["counts_logical"], {"01": 512})
        self.assertEqual(tomography_record["classical_bit_map"], {"0": 0, "1": 1})
        self.assertEqual(tomography_record["bitstring_order"], "classical_bit_0_rightmost")
        calibration_record = next(r for r in result["results"]["raw_counts"] if r["circuit_id"] == "cal_q1_z_0" and r["repetition"] == 1)
        self.assertEqual(calibration_record["classical_bit_map"], {"0": 1})
        self.assertEqual(calibration_record["counts_logical"], {"1": 512})

    def test_explicit_leftmost_bit_order(self):
        changed = json.loads(json.dumps(self.input))
        tomo = next(j for j in changed["jobs"] if j["circuit_id"] == "tomo_zz" and j["repetition"] == 1)
        tomo["counts"] = {"10": 512}
        result = normalize_openquantum_counts(
            changed, self.manifest, "aqt:ibex-q1", 512,
            execution_type="hardware", is_physical=True,
            bitstring_order="classical_bit_0_leftmost",
        )
        record = next(r for r in result["results"]["raw_counts"] if r["circuit_id"] == "tomo_zz" and r["repetition"] == 1)
        self.assertEqual(record["counts_logical"], {"10": 512})

    def test_canonicalizer_rejects_unsupported_or_incomplete_mapping(self):
        with self.assertRaises(ValueError):
            canonicalize_counts({"10": 512}, {"0": 0, "1": 1}, "unknown")
        with self.assertRaises(ValueError):
            canonicalize_counts({"10": 512}, {"0": 0}, "classical_bit_0_rightmost")

        with self.assertRaises(ValueError):
            canonicalize_counts({"10": 512}, {"0": 0, 0: 1}, "classical_bit_0_rightmost")

    def test_boolean_counts_and_nonfinite_credit_values_are_rejected(self):
        changed = json.loads(json.dumps(self.input))
        changed["jobs"][0]["counts"] = {"00": True}
        with self.assertRaises(ValueError):
            normalize_openquantum_counts(
                changed, self.manifest, "aqt:ibex-q1", 512,
                execution_type="hardware", is_physical=True,
            )
        with self.assertRaises(ValueError):
            normalize_openquantum_counts(
                self.input, self.manifest, "aqt:ibex-q1", 512,
                execution_type="hardware", is_physical=True,
                credits_spent=float("nan"),
            )

    def test_billing_not_assumed_without_explicit_verification(self):
        result = normalize_openquantum_counts(
            self.input, self.manifest, "aqt:ibex-q1", 512,
            execution_type="hardware", is_physical=True,
        )
        self.assertEqual(result["execution"]["billing"]["status"], "unknown")
        self.assertFalse(result["execution"]["billing"]["verified"])
        self.assertIsNone(result["execution"]["billing"]["amount_usd"])

    def test_verified_credit_metadata_is_recorded_not_converted_to_usd(self):
        result = normalize_openquantum_counts(
            self.input, self.manifest, "aqt:ibex-q1", 512,
            execution_type="hardware", is_physical=True,
            credits_spent=17.5, billing_verified=True,
        )
        self.assertEqual(result["execution"]["billing"]["status"], "covered_by_credits")
        self.assertIsNone(result["execution"]["billing"]["amount_usd"])
        self.assertEqual(result["provider_metadata"]["credits_spent"], 17.5)
        with self.assertRaises(ValueError):
            normalize_openquantum_counts(
                self.input, self.manifest, "aqt:ibex-q1", 512,
                execution_type="hardware", is_physical=True, billing_verified=True,
            )

    def test_incomplete_repetition_rejected(self):
        broken = {"jobs": self.jobs[:-1]}
        with self.assertRaises(ValueError):
            normalize_openquantum_counts(
                broken, self.manifest, "aqt:ibex-q1", 512,
                execution_type="hardware", is_physical=True,
            )

    def test_counts_width_and_shots_validated(self):
        bad = json.loads(json.dumps(self.input))
        bad["jobs"][0]["counts"] = {"0": 512}
        with self.assertRaises(ValueError):
            normalize_openquantum_counts(
                bad, self.manifest, "aqt:ibex-q1", 512,
                execution_type="hardware", is_physical=True,
            )
        bad = json.loads(json.dumps(self.input))
        bad["jobs"][0]["counts"] = {"00": 511}
        with self.assertRaises(ValueError):
            normalize_openquantum_counts(
                bad, self.manifest, "aqt:ibex-q1", 512,
                execution_type="hardware", is_physical=True,
            )

    def test_hardware_must_be_explicitly_physical(self):
        with self.assertRaises(ValueError):
            normalize_openquantum_counts(
                self.input, self.manifest, "aqt:ibex-q1", 512,
                execution_type="hardware", is_physical=False,
            )


if __name__ == "__main__":
    unittest.main()
