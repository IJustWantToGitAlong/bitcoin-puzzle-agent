# Paper-specific canonical-residue phase oracle

**Status: exact small-width integration tested; not a complete Shor circuit.**

This experiment ports the Appendix D phase-oracle tree from [How Small Can a Single Shor Run Be?](https://arxiv.org/abs/2611.31585) and the authors' [reference implementation](https://github.com/a85tract/secp256k1-shor-runs/blob/main/src/o1/hexwin_add.py).

## What is integrated

For every raw Eisenstein residue \((a,b)\) at widths \(W=2\) and \(W=3\), the runner:

1. Applies the existing reversible in-place conversion \((a,b)\leftrightarrow(x'',s,j)\).
2. Maps each canonical representative to a toy finite-field payload table and executes the measured-carry three-unit selection.
3. Synthesizes the paper's phase oracle: a one-hot register for \(b''/2\), a canonical a-coordinate caterpillar tree, and an outer sign/unit decision tree. The phase function is compiled from the actual measurement records.
4. Compares the synthesized phase mask with an independent bit-sliced truth-table reference.
5. Applies the inverse conversion and verifies that every raw residue is restored.

The test suite checks all \(2^{2W}\) raw residues, both forced common measurement outcomes, and eight seeded common-outcome branches per width. It checks data-map correctness, exact unit selection, phase correction up to global phase, unchanged address/descriptor registers, inverse restoration, and clean temporary ancillas.

## Resource interpretation

The generated [JSON report](../reports/toy_eisenstein_paper_phase_oracle.json) records conversion, selection, phase-oracle, and inverse Toffoli counts; X-basis measurements; CNOT/X counts in the phase oracle; one-hot size; tree nodes/leaves; conditional CZ terms; and peak live logical qubits.

These are **logical toy-circuit counts** from a bit-sliced phase-aware branch simulator. They are not physical gate counts, T counts, routed depth, or a state-vector simulation. The payload table contains toy finite-field values satisfying \(\beta^2x=-x-\beta x\), not secp256k1 points.

## What remains

Sequential QROM x/y payload reads, controlled y-negation, and the point-addition accumulator are not integrated. The current test does not demonstrate a complete coherent 256-bit ECDLP oracle, Shor execution, Grover execution, or any Puzzle #71 key search. No QPU job is submitted.
