import unittest

import numpy as np
from scipy.stats import t

from scripts.quantum_statistics import mean_t_confidence_interval


class MeanTIntervalTests(unittest.TestCase):
    def test_known_five_sample_interval(self):
        values = np.array([0.95, 0.96, 0.97, 0.98, 0.99])
        expected_half = t.ppf(0.975, 4) * np.std(values, ddof=1) / np.sqrt(5)
        result = mean_t_confidence_interval(values)
        self.assertAlmostEqual(result[0], values.mean() - expected_half, places=12)
        self.assertAlmostEqual(result[1], values.mean() + expected_half, places=12)

    def test_supports_any_repeat_count(self):
        result = mean_t_confidence_interval([0.9, 0.91, 0.92, 0.93, 0.94, 0.95, 0.96])
        self.assertEqual(len(result), 2)
        self.assertLess(result[0], 0.93)
        self.assertGreater(result[1], 0.93)

    def test_invalid_samples_rejected(self):
        with self.assertRaises(ValueError):
            mean_t_confidence_interval([1.0])
        with self.assertRaises(ValueError):
            mean_t_confidence_interval([1.0, float("nan")])
        with self.assertRaises(ValueError):
            mean_t_confidence_interval([1.0, 2.0], confidence=1.0)


if __name__ == "__main__":
    unittest.main()
