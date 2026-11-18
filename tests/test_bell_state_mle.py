import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from bell_state_mle import PHI, _measurement_model, reconstruct_mle


class PhysicalTomographyTests(unittest.TestCase):
    def test_ideal_bell_counts_reconstruct_physical_state(self):
        rho = np.outer(PHI, PHI.conj())
        calibrations = {(q, basis): np.eye(2) for q in (0, 1) for basis in "XYZ"}
        distributions = {}
        for b0 in "XYZ":
            for b1 in "XYZ":
                key = b0 + b1
                model = _measurement_model(key, calibrations)
                probabilities = np.real(model @ rho.reshape(16))
                distributions[key] = probabilities
        np.testing.assert_allclose(distributions["XX"], [0.5, 0.0, 0.0, 0.5], atol=1e-10)
        np.testing.assert_allclose(distributions["YY"], [0.0, 0.5, 0.5, 0.0], atol=1e-10)
        np.testing.assert_allclose(distributions["ZZ"], [0.5, 0.0, 0.0, 0.5], atol=1e-10)
        fit = reconstruct_mle(distributions, calibrations)
        self.assertAlmostEqual(fit["trace"], 1.0, places=8)
        self.assertGreaterEqual(fit["minimum_density_eigenvalue"], -1e-9)
        self.assertGreater(fit["bell_phi_plus_fidelity"], 0.995)

    def test_noisy_bell_state_is_positive_semidefinite(self):
        pure = np.outer(PHI, PHI.conj())
        rho = 0.97 * pure + 0.03 * np.eye(4) / 4
        calibrations = {(q, basis): np.eye(2) for q in (0, 1) for basis in "XYZ"}
        distributions = {}
        for b0 in "XYZ":
            for b1 in "XYZ":
                key = b0 + b1
                distributions[key] = np.real(_measurement_model(key, calibrations) @ rho.reshape(16))
        fit = reconstruct_mle(distributions, calibrations)
        self.assertAlmostEqual(fit["trace"], 1.0, places=8)
        self.assertGreaterEqual(fit["minimum_density_eigenvalue"], -1e-9)
        self.assertGreater(fit["bell_phi_plus_fidelity"], 0.95)


if __name__ == "__main__":
    unittest.main()
