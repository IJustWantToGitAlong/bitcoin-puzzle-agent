import math
import unittest

from scripts.ionq_f17_order_two_benchmark import build_benchmark_circuit, compact_active_qubits


def sparse_basis_simulation(circuit):
    """Exactly simulate this X/CX/CCX/H circuit without a 2**29 statevector."""
    amplitudes = {0: 1.0 + 0.0j}
    measured = {}

    for item in circuit.data:
        name = item.operation.name
        wires = [circuit.find_bit(q).index for q in item.qubits]

        if name == "measure":
            clbit = circuit.find_bit(item.clbits[0]).index
            measured[wires[0]] = clbit
            continue

        updated = {}
        for state, amplitude in amplitudes.items():
            if name == "h":
                bit = (state >> wires[0]) & 1
                target0 = state & ~(1 << wires[0])
                target1 = target0 | (1 << wires[0])
                sign = -1.0 if bit else 1.0
                updated[target0] = updated.get(target0, 0j) + amplitude / math.sqrt(2)
                updated[target1] = updated.get(target1, 0j) + sign * amplitude / math.sqrt(2)
            elif name == "x":
                target = state ^ (1 << wires[0])
                updated[target] = updated.get(target, 0j) + amplitude
            elif name == "cx":
                control, target_wire = wires
                target = state ^ (((state >> control) & 1) << target_wire)
                updated[target] = updated.get(target, 0j) + amplitude
            elif name == "ccx":
                control_a, control_b, target_wire = wires
                toggle = ((state >> control_a) & 1) & ((state >> control_b) & 1)
                target = state ^ (toggle << target_wire)
                updated[target] = updated.get(target, 0j) + amplitude
            else:
                raise AssertionError(f"Unexpected operation in benchmark: {name}")
        amplitudes = updated

    probabilities = {}
    for state, amplitude in amplitudes.items():
        classical = 0
        for qubit, clbit in measured.items():
            classical |= ((state >> qubit) & 1) << clbit
        probabilities[classical] = probabilities.get(classical, 0.0) + abs(amplitude) ** 2
    return probabilities, amplitudes


class IonQF17BenchmarkTests(unittest.TestCase):
    def test_compaction_removes_idle_logical_wires_and_preserves_ideal_outputs(self):
        original = build_benchmark_circuit()
        compact, mapping = compact_active_qubits(original)

        self.assertEqual(original.num_qubits, 29)
        self.assertEqual(compact.num_qubits, 20)
        self.assertEqual(len(mapping), 20)
        self.assertEqual(set(mapping.values()), set(range(20)))

        probabilities, amplitudes = sparse_basis_simulation(compact)
        self.assertEqual(set(probabilities), {0b00, 0b11})
        self.assertAlmostEqual(probabilities[0b00], 0.5, places=10)
        self.assertAlmostEqual(probabilities[0b11], 0.5, places=10)
        self.assertEqual(len(amplitudes), 2)

    def test_ideal_outputs_are_only_correlated_00_and_11(self):
        circuit = build_benchmark_circuit()
        self.assertEqual(circuit.num_qubits, 29)
        self.assertEqual(circuit.num_clbits, 2)
        probabilities, amplitudes = sparse_basis_simulation(circuit)

        self.assertEqual(set(probabilities), {0b00, 0b11})
        self.assertAlmostEqual(probabilities[0b00], 0.5, places=10)
        self.assertAlmostEqual(probabilities[0b11], 0.5, places=10)
        self.assertAlmostEqual(sum(probabilities.values()), 1.0, places=10)
        self.assertEqual(len(amplitudes), 2)


if __name__ == "__main__":
    unittest.main()
