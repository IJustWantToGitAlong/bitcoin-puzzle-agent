import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from buda_orbit_job import run_job
from aggregate_buda_orbit_jobs import aggregate
from make_buda_orbit_batch import make_batch
from buda_orbit_burnside import orbit_count, fixed_point_counts, orbit_size_histogram


class BudaOrbitJobTests(unittest.TestCase):
    def test_complete_small_ring_matches_closed_form(self):
        width = 5
        total = 4 ** width
        result = run_job({"schema_version": 1, "width": width, "start_index": 0, "stop_index": total})
        self.assertEqual(result["orbit_size_histogram"], {"1": 1, "3": 1, "6": (total - 4) // 6})
        self.assertEqual(result["represented_residues"], total)

    def test_partitioned_results_aggregate_and_validate_exact_coverage(self):
        width, total, chunk = 4, 4 ** 4, 73
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for i, start in enumerate(range(0, total, chunk)):
                stop = min(start + chunk, total)
                result = run_job({"schema_version": 1, "width": width, "start_index": start, "stop_index": stop})
                (folder / f"{i:03d}.json").write_text(json.dumps(result), encoding="utf-8")
            report = aggregate(sorted(folder.glob("*.json")))
            self.assertTrue(report["all_checks_passed"])
            self.assertTrue(report["intervals_cover_exactly_once"])
            self.assertEqual(report["residue_space_size"], total)

    def test_aggregator_rejects_gap(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for start, stop in ((0, 100), (101, 256)):
                result = run_job({"schema_version": 1, "width": 4, "start_index": start, "stop_index": stop})
                (folder / f"{start}.json").write_text(json.dumps(result), encoding="utf-8")
            with self.assertRaises(ValueError):
                aggregate(sorted(folder.glob("*.json")))

    def test_batch_generator_creates_disjoint_job_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "batch.zip"
            report = make_batch(path, [2], 4)
            self.assertEqual(report["job_count"], 4)
            with zipfile.ZipFile(path) as archive:
                self.assertEqual(len([n for n in archive.namelist() if n.endswith("/task.json")]), 4)


    def test_burnside_formula_matches_brute_force_for_small_moduli(self):
        for modulus in range(1, 25):
            representatives = 0
            for a in range(modulus):
                for b in range(modulus):
                    orbit = set()
                    x, y = a, b
                    for _ in range(3):
                        orbit.add((x, y))
                        orbit.add((-x % modulus, -y % modulus))
                        x, y = (-y % modulus, (x - y) % modulus)
                    if (a, b) == min(orbit):
                        representatives += 1
            self.assertEqual(orbit_count(modulus), representatives, f'modulus={modulus}')

    def test_burnside_fixed_point_counts(self):
        self.assertEqual(fixed_point_counts(12), {
            'I': 144, '-I': 4, 'A': 3, '-A': 1, 'A^2': 3, '-A^2': 1
        })
        self.assertEqual(orbit_count(2 ** 12), (4 ** 12 + 8) // 6)


    def test_general_modulus_orbit_histogram_matches_direct_enumeration(self):
        for modulus in range(1, 31):
            observed = {}
            for a in range(modulus):
                for b in range(modulus):
                    orbit = set()
                    x, y = a, b
                    for _ in range(3):
                        orbit.add((x, y))
                        orbit.add((-x % modulus, -y % modulus))
                        x, y = (-y % modulus, (x - y) % modulus)
                    if (a, b) == min(orbit):
                        observed[len(orbit)] = observed.get(len(orbit), 0) + 1
            expected = {
                size: count
                for size, count in orbit_size_histogram(modulus).items()
                if count
            }
            self.assertEqual(expected, observed, f"modulus={modulus}")

    def test_general_modulus_special_cases(self):
        self.assertEqual(orbit_size_histogram(5), {1: 1, 2: 0, 3: 0, 6: 4})
        self.assertEqual(orbit_size_histogram(6), {1: 1, 2: 1, 3: 1, 6: 5})
        self.assertEqual(orbit_size_histogram(8), {1: 1, 2: 0, 3: 1, 6: 10})
        self.assertEqual(orbit_size_histogram(9), {1: 1, 2: 1, 3: 0, 6: 13})


    def test_orbit_histogram_sums_to_burnside_orbit_count(self):
        for modulus in range(1, 101):
            self.assertEqual(
                sum(orbit_size_histogram(modulus).values()),
                orbit_count(modulus),
                f"modulus={modulus}",
            )

    def test_burnside_functions_reject_nonpositive_or_invalid_moduli(self):
        for invalid in (0, -1, True, 3.5):
            with self.subTest(modulus=invalid):
                with self.assertRaises(ValueError):
                    orbit_count(invalid)
                with self.assertRaises(ValueError):
                    fixed_point_counts(invalid)
                with self.assertRaises(ValueError):
                    orbit_size_histogram(invalid)

    def test_rejects_invalid_task(self):
        with self.assertRaises(ValueError):
            run_job({"schema_version": 1, "width": 16, "start_index": 0, "stop_index": 1})


if __name__ == "__main__":
    unittest.main()
