import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
import math
import re

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from portable_bell_qasm import build_portable_bell_circuits, write_bundle


def simulate_qasm_probabilities(qasm, measured_qubits):
    """Tiny ideal state-vector interpreter for the emitted H/X/S/SDG/CX subset."""
    state = [1+0j, 0j, 0j, 0j]
    h = [[1/math.sqrt(2), 1/math.sqrt(2)], [1/math.sqrt(2), -1/math.sqrt(2)]]
    x = [[0, 1], [1, 0]]
    s = [[1, 0], [0, 1j]]
    sdg = [[1, 0], [0, -1j]]
    matrices = {"h": h, "x": x, "s": s, "sdg": sdg}

    def apply_single(matrix, qubit):
        for index in range(4):
            if (index >> qubit) & 1:
                continue
            paired = index | (1 << qubit)
            a, b = state[index], state[paired]
            state[index] = matrix[0][0]*a + matrix[0][1]*b
            state[paired] = matrix[1][0]*a + matrix[1][1]*b

    for line in qasm.splitlines():
        line = line.strip()
        if not line or line.startswith(("OPENQASM", "include", "qreg", "creg", "measure")):
            continue
        if line.startswith("cx "):
            qubits = [int(x) for x in re.findall(r"q\[(\d+)\]", line)]
            control, target = qubits
            for index in range(4):
                if ((index >> control) & 1) and not ((index >> target) & 1):
                    paired = index ^ (1 << target)
                    state[index], state[paired] = state[paired], state[index]
        else:
            gate = line.split()[0]
            qubit = int(re.search(r"q\[(\d+)\]", line).group(1))
            apply_single(matrices[gate], qubit)
    probabilities = {}
    for index, amplitude in enumerate(state):
        bits = "".join(str((index >> q) & 1) for q in measured_qubits)
        probabilities[bits] = probabilities.get(bits, 0.0) + abs(amplitude)**2
    return probabilities


class PortableBellQasmTests(unittest.TestCase):
    def test_manifest_contains_nine_tomography_and_twelve_calibration_circuits(self):
        manifest = build_portable_bell_circuits()
        self.assertEqual(manifest["circuit_count"], 21)
        tomography = [c for c in manifest["circuits"] if c["role"] == "measurement"]
        calibration = [c for c in manifest["circuits"] if c["role"] == "calibration"]
        self.assertEqual(len(tomography), 9)
        self.assertEqual(len(calibration), 12)
        self.assertEqual({c["basis"] for c in tomography}, {a+b for a in "XYZ" for b in "XYZ"})

    def test_tomography_circuits_prepare_phi_plus_and_measure_both(self):
        manifest = build_portable_bell_circuits()
        for circuit in manifest["circuits"]:
            if circuit["role"] != "measurement":
                continue
            qasm = circuit["qasm"]
            self.assertIn("h q[0];\ncx q[0],q[1];", qasm)
            self.assertIn("measure q[0] -> c[0];", qasm)
            self.assertIn("measure q[1] -> c[1];", qasm)
            self.assertIn("OPENQASM 2.0;", qasm)

    def test_y_basis_rotation_uses_sdg_then_h(self):
        manifest = build_portable_bell_circuits()
        qasm = next(c["qasm"] for c in manifest["circuits"] if c["circuit_id"] == "tomo_yy")
        self.assertIn("sdg q[0];\nh q[0];", qasm)
        self.assertIn("sdg q[1];\nh q[1];", qasm)

    def test_calibration_preparation_and_measurement_mapping(self):
        manifest = build_portable_bell_circuits()
        cal0 = next(c for c in manifest["circuits"] if c["circuit_id"] == "cal_q0_y_1")
        cal1 = next(c for c in manifest["circuits"] if c["circuit_id"] == "cal_q1_z_0")
        cal_x = next(c for c in manifest["circuits"] if c["circuit_id"] == "cal_q0_x_0")
        cal_y0 = next(c for c in manifest["circuits"] if c["circuit_id"] == "cal_q1_y_0")
        self.assertIn("x q[0];\nh q[0];\ns q[0];\nsdg q[0];\nh q[0];", cal0["qasm"])
        self.assertIn("measure q[0] -> c[0];", cal0["qasm"])
        self.assertNotIn("x q[1];", cal1["qasm"])
        self.assertIn("measure q[1] -> c[0];", cal1["qasm"])
        self.assertIn("h q[0];\nh q[0];", cal_x["qasm"])
        self.assertIn("h q[1];\ns q[1];\nsdg q[1];\nh q[1];", cal_y0["qasm"])
        self.assertEqual(cal1["classical_bit_map"], {"0": 1})
        self.assertEqual(cal1["classical_bit_map"], {"0": 1})

    def test_ideal_tomography_correlations_match_bell_state(self):
        manifest = build_portable_bell_circuits()
        for circuit in manifest["circuits"]:
            if circuit["role"] != "measurement":
                continue
            probabilities = simulate_qasm_probabilities(circuit["qasm"], [0, 1])
            self.assertAlmostEqual(sum(probabilities.values()), 1.0, places=12)
            basis = circuit["basis"]
            if basis in ("XX", "ZZ"):
                self.assertAlmostEqual(probabilities.get("00", 0.0), 0.5, places=12)
                self.assertAlmostEqual(probabilities.get("11", 0.0), 0.5, places=12)
                self.assertAlmostEqual(probabilities.get("01", 0.0), 0.0, places=12)
                self.assertAlmostEqual(probabilities.get("10", 0.0), 0.0, places=12)
            elif basis == "YY":
                self.assertAlmostEqual(probabilities.get("01", 0.0), 0.5, places=12)
                self.assertAlmostEqual(probabilities.get("10", 0.0), 0.5, places=12)
                self.assertAlmostEqual(probabilities.get("00", 0.0), 0.0, places=12)
                self.assertAlmostEqual(probabilities.get("11", 0.0), 0.0, places=12)
            else:
                for outcome in ("00", "01", "10", "11"):
                    self.assertAlmostEqual(probabilities.get(outcome, 0.0), 0.25, places=12)

    def test_all_calibration_eigenstates_measure_deterministically(self):
        manifest = build_portable_bell_circuits()
        for circuit in manifest["circuits"]:
            if circuit["role"] != "calibration":
                continue
            probabilities = simulate_qasm_probabilities(circuit["qasm"], circuit["qubits_measured"])
            expected = str(circuit["prepared_bit"])
            self.assertAlmostEqual(probabilities.get(expected, 0.0), 1.0, places=12)
            self.assertAlmostEqual(sum(probabilities.values()), 1.0, places=12)

    def test_write_bundle_is_complete_and_json_round_trips(self):
        with tempfile.TemporaryDirectory() as temp:
            result = write_bundle(Path(temp))
            manifest_path = Path(result["manifest_path"])
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(result["circuit_count"], 21)
            self.assertEqual(len(manifest["circuits"]), 21)
            for circuit in manifest["circuits"]:
                qasm_path = manifest_path.parent / circuit["qasm_file"]
                self.assertTrue(qasm_path.is_file())
                self.assertTrue(qasm_path.read_text(encoding="utf-8").startswith("OPENQASM 2.0;"))


if __name__ == "__main__":
    unittest.main()
