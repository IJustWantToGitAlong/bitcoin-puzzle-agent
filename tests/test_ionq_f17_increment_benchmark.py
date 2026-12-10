"""Offline verification for the bounded IonQ F17 increment circuit."""
from scripts.reversible_f17_addition import ANCILLA_BASE, X_BASE, Z_BASE, _Builder


def _apply(state: int, gates: list[tuple]) -> int:
    for gate in gates:
        if gate[0] == "X":
            state ^= 1 << gate[1]
        else:
            _, control_a, control_b, target = gate
            if ((state >> control_a) & 1) and ((state >> control_b) & 1):
                state ^= 1 << target
    return state


def test_f17_increment_all_valid_values_and_inverse() -> None:
    builder = _Builder()
    builder.controlled_f17_increment(1, X_BASE)
    gates = builder.gates

    for z in range(17):
        initial = (1 << X_BASE) | (z << Z_BASE)
        output = _apply(initial, gates)
        x_value = (output >> X_BASE) & 0b11111
        z_value = (output >> Z_BASE) & 0b11111
        ancillas = (output >> ANCILLA_BASE) & 0b111
        assert (x_value, z_value, ancillas) == (1, (z + 1) % 17, 0)
        assert _apply(output, list(reversed(gates))) == initial


def test_f17_increment_leaves_non_field_encodings_fixed() -> None:
    builder = _Builder()
    builder.controlled_f17_increment(1, X_BASE)
    gates = builder.gates

    for z in range(17, 32):
        initial = (1 << X_BASE) | (z << Z_BASE)
        output = _apply(initial, gates)
        assert output == initial


def test_f17_increment_logical_gate_counts_are_stable() -> None:
    builder = _Builder()
    builder.controlled_f17_increment(1, X_BASE)
    counts = builder.gates
    assert sum(gate[0] == "CCX" for gate in counts) == 350
    assert sum(gate[0] == "X" for gate in counts) == 338
