import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from grover_toy_simulator import simulate_grover, build_report


class GroverToySimulatorTests(unittest.TestCase):
    def test_four_state_one_iteration_finds_target(self):
        result = simulate_grover(2, [2], 1)
        self.assertAlmostEqual(result["success_probability"], 1.0, places=12)
        self.assertAlmostEqual(result["total_state_probability"], 1.0, places=12)

    def test_sixteen_state_three_iterations_match_theory(self):
        result = simulate_grover(4, [3], 3)
        report = build_report()
        self.assertAlmostEqual(result["success_probability"], 0.9613189697265625, places=12)
        self.assertAlmostEqual(report["simulated_success_probability"], report["theoretical_success_probability"], places=12)
        self.assertAlmostEqual(result["total_state_probability"], 1.0, places=12)

    def test_multiple_marked_states(self):
        result = simulate_grover(3, [1, 6], 1)
        self.assertAlmostEqual(result["total_state_probability"], 1.0, places=12)
        self.assertGreaterEqual(result["success_probability"], 0.0)
        self.assertLessEqual(result["success_probability"], 1.0)

    def test_invalid_simulation_inputs(self):
        with self.assertRaises(ValueError):
            simulate_grover(0, [0], 1)
        with self.assertRaises(ValueError):
            simulate_grover(2, [0], -1)
        with self.assertRaises(ValueError):
            simulate_grover(2, [], 1)
        with self.assertRaises(ValueError):
            simulate_grover(2, [4], 1)
        with self.assertRaises(ValueError):
            simulate_grover(2, [0, 1, 2, 3], 1)


if __name__ == "__main__":
    unittest.main()
