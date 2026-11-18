import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from bell_tomography_bootstrap import _concurrence, _negativity, _partial_transpose


class TomographyBootstrapTests(unittest.TestCase):
    def test_bell_state_entanglement_metrics(self):
        phi = np.array([1, 0, 0, 1], dtype=complex) / np.sqrt(2)
        rho = np.outer(phi, phi.conj())
        self.assertAlmostEqual(_concurrence(rho), 1.0, places=7)
        self.assertAlmostEqual(_negativity(rho), 0.5, places=7)

    def test_separable_state_has_zero_entanglement_metrics(self):
        rho = np.zeros((4, 4), dtype=complex)
        rho[0, 0] = 1.0
        self.assertAlmostEqual(_concurrence(rho), 0.0, places=7)
        self.assertAlmostEqual(_negativity(rho), 0.0, places=7)

    def test_partial_transpose_preserves_trace(self):
        rho = np.eye(4, dtype=complex) / 4
        self.assertAlmostEqual(np.trace(_partial_transpose(rho)).real, 1.0)


if __name__ == "__main__":
    unittest.main()
