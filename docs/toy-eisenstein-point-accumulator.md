# Integrated toy Eisenstein QROM and group accumulator

**Status: exact small-field verification at W=2 and W=3; no physical QPU execution.**

This experiment advances the canonical-residue phase-oracle work by integrating separate x- and y-coordinate table reads, controlled y-negation, the six-unit group action, and an accumulator.

## Circuit path

For each raw ring residue, the paper-specific in-place converter produces the canonical representative and sign/unit descriptor:

\[
(a,b)\longrightarrow(x'',s,j_0,j_1).
\]

Three separate reversible XOR-QROM reads use the canonical \((a,b)\) address:

1. Read \((x_T,\beta x_T)\), then run the forward measured-carry x-coordinate selection.
2. Read \(y_T\), then apply controlled \(y\mapsto(-1)^s y\).
3. Read the toy group-coordinate pair \((k_T,\lambda k_T)\) plus an explicit infinity flag.

The toy group-coordinate pair is selected with the same six-unit identity over the group order, sign-negated, and added reversibly to an accumulator modulo the toy group order. That is an isomorphic cyclic-group accumulator, not an affine-coordinate EC addition circuit.

The point payload follows the paper's measurement-assisted pattern. The residual \(D_b\) is measured in the X basis after x selection; after the group accumulator operation, \(D_x\) and \(D_y\) are measured in the X basis. Their measurement records are appended to the carry records from the measured-carry selector. **One combined canonical-residue phase oracle** then corrects all deferred phases. The group-coordinate QROM is reversibly uncomputed, and the Eisenstein descriptor conversion is inverted to restore the raw ring input.

The QROM itself is a deliberately simple equality-chain baseline: each row computes a clean multi-bit address flag with a Toffoli ladder, XORs its payload, and uncomputes the ladder. It is not the paper's resource-optimized unary-iteration QROM.

## Exact verification domain

| Width | Field | Group order | Raw ring residues | Canonical representatives | Accumulator states | Basis lanes per branch |
|---:|---:|---:|---:|---:|---:|---:|
| W=2 | \(p=13\) | 19 | 16 | 4 | 19 | 304 |
| W=3 | \(p=67\) | 73 | 64 | 12 | 73 | 4,672 |

For each width, the runner checks all basis lanes under ten common measurement branches: forced-zero, forced-one, and eight seeded common-outcome streams. It verifies:

- exact canonical conversion and all three QROM payload reads;
- exact selected x-coordinate, residual pair and controlled y-negation before measurement;
- X-basis measurement records for Db, Dx and Dy, corrected by one combined deferred phase oracle;
- six-unit group-scalar selection and reversible group-index accumulation;
- modular accumulator addition for every initial accumulator state;
- an independent affine-curve check \(P_{\rm acc}+P_{\rm selected}=P_{\rm result}\);
- inverse restoration, global final phase, group-QROM cleanup, and clean work ancillas.

The zero ring residue is represented by the point at infinity with an explicit flag. This intentionally tests the identity case and differs from the existing ring-QROM report's special nonzero lift for the zero residue.

## Important accounting boundary

The accumulator is stored in the cyclic group coordinate relative to the known toy generator. Modular addition of these indices is isomorphic to the toy elliptic-curve group law. The affine point_add routine is used only as an independent classical cross-check; **it is not implemented as a reversible affine-coordinate point-addition circuit**. The forward-only x-selection outputs are X-measured and phase-corrected rather than passed through a reference inverse that leaves a dirty carry ancilla for noncanonical residuals.

The reported Toffoli counts are logical counts from the bit-sliced branch simulator. They do not include physical routing, error correction, a secp256k1 arithmetic circuit, or a complete Shor run. The measurement simulator is phase-aware but is not a general noisy state-vector simulator.

## Reproduction

~~~bash
python -m unittest discover -s tests -p 'test_toy_eisenstein_point_accumulator.py' -v
python scripts/toy_eisenstein_point_accumulator.py --output reports/toy_eisenstein_point_accumulator.json
~~~

## Next milestone

Replace the group-index accumulator with a reversible affine-coordinate toy point-addition circuit and explicitly handle identity, doubling, inverse-point, and zero-y cases. Compare that circuit with the current cyclic-group baseline before attempting larger toy widths.
