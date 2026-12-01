# Integrated toy Eisenstein QROM and group accumulator

**Status: exact small-field verification at W=2 and W=3; no physical QPU execution.**

This experiment advances the canonical-residue phase-oracle work by integrating separate x- and y-coordinate table reads, controlled y-negation, the six-unit group action, and an accumulator.

## Circuit path

For each raw ring residue, the paper-specific in-place converter produces the canonical representative and the sign/unit descriptor:

\[
(a,b)\longrightarrow(x'',s,j_0,j_1).
\]

Two separate reversible XOR-QROM reads use the canonical \((a,b)\) address:

1. Read \((x_T,\beta x_T)\), then run the forward measured-carry select_mcarry x-coordinate selection and apply the published canonical-residue caterpillar phase oracle to correct its deferred measurement phase.
2. Read \((y_T,k_T,\lambda k_T,\text{infinity})\), apply controlled \(y\mapsto(-1)^s y\), and select \((-1)^s\lambda^j k_T\) with the same pair identity over the toy group order.

The selected group scalar is added reversibly to an accumulator modulo the toy group order. The y/group payload is uncomputed after copying selected y and the infinity flag to output registers. The forward-only measured-carry x-selection pair (selected x plus residual) is deliberately retained as output: attempting to apply the reference pair inverse to its noncanonical residual representation leaves one nonzero carry ancilla. The Eisenstein descriptor conversion is still inverted, restoring the raw ring input.

The QROM is deliberately a simple equality-chain baseline: each row computes a clean multi-bit address flag with a Toffoli ladder, XORs its payload, and uncomputes the ladder. It is not the paper's resource-optimized unary-iteration QROM.

## Exact verification domain

| Width | Field | Group order | Raw ring residues | Canonical representatives | Accumulator states | Basis lanes per branch |
|---:|---:|---:|---:|---:|---:|---:|
| W=2 | \(p=13\) | 19 | 16 | 4 | 19 | 304 |
| W=3 | \(p=67\) | 73 | 64 | 12 | 73 | 4,672 |

For each width, the runner checks all basis lanes under ten common measurement branches: forced-zero, forced-one, and eight seeded common-outcome streams. It verifies:

- exact canonical conversion and both QROM payload reads;
- exact selected x-coordinate and residual pair;
- the deferred phase oracle against an independent bit-sliced truth table;
- controlled y-negation and the six-unit group scalar;
- modular accumulator addition for every initial accumulator state;
- an independent affine-curve check \(P_{\rm acc}+P_{\rm selected}=P_{\rm result}\);
- inverse restoration, global final phase, clean work ancillas, and retained selected-point outputs.

The zero ring residue is represented by the point at infinity with an explicit flag. This intentionally tests the identity case and differs from the existing ring-QROM report's special nonzero lift for the zero residue.

## Important accounting boundary

The accumulator is stored in the cyclic group coordinate relative to the known toy generator. Modular addition of these indices is isomorphic to the toy elliptic-curve group law. The affine point_add routine is used only as an independent classical cross-check; **it is not implemented as a reversible affine-coordinate point-addition circuit**. The forward-only x pair is retained as output rather than forced through an inverse that leaves a dirty carry ancilla for noncanonical residuals.

The reported Toffoli counts are logical counts from the bit-sliced branch simulator. They do not include physical routing, error correction, a secp256k1 arithmetic circuit, or a complete Shor run. The measurement simulator is phase-aware but is not a general noisy state-vector simulator.

## Reproduction

~~~bash
python -m unittest discover -s tests -p 'test_toy_eisenstein_point_accumulator.py' -v
python scripts/toy_eisenstein_point_accumulator.py --output reports/toy_eisenstein_point_accumulator.json
~~~

## Next milestone

Replace the group-index accumulator with a reversible affine-coordinate toy point-addition circuit and explicitly handle identity, doubling, inverse-point, and zero-y cases. Compare that circuit with the current cyclic-group baseline before attempting larger toy widths.
