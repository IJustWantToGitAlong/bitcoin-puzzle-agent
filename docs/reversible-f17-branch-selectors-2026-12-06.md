# Reversible arithmetic F17 branch selectors — 2026-12-06

## Verified result

The repository now computes the four mutually exclusive affine-addition branch selectors coherently from canonical input-point registers on

`y^2 = x^3 + x + 4 (mod 17)`.

The circuit uses:
- bitwise XOR differences to test x and y equality;
- the gate-level F17 modular adder to compute `y1+y2 mod 17`;
- reversible zero/nonzero predicates;
- reversible AND/OR logic to produce four one-hot selector bits.

No point-pair lookup table is used. The circuit preserves both input points and reverses all arithmetic/comparator scratch while leaving the four selector bits in the caller's target register.

**CI verified:** [Quantum Offline Tests run 231](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47605387665) completed successfully on 6 December 2026. Both dedicated tests and direct script/report execution passed.

## Exhaustive result

| Measure | Verified value |
|---|---:|
| Group elements including infinity | 14 |
| Ordered point pairs | 196 |
| Output selector patterns per pair | 3 |
| Basis cases | 588 |
| Full inverse restoration cases | 588 |
| Identity selector | 27 pairs |
| Distinct-x selector | 144 pairs |
| Ordinary-doubling selector | 12 pairs |
| Equal-x inverse selector | 13 pairs |
| Logical qubits | 56 |
| Work qubits returned to zero | 30 |
| X gates | 3,472 |
| CX gates | 54 |
| CCX gates | 3,568 |
| Total gates | 7,094 |

For each valid group-pair input, the selector delta from the arbitrary initial four-bit selector pattern is exactly one-hot. The full inverse restores all 588 basis inputs and clears all four selector bits.

## Scope and next step

This is a selector oracle, not point addition. It does not execute the distinct-x, doubling, inverse, or identity arithmetic branch. The next milestone is to use these computed selector bits to control the already verified branch circuits, then uncompute the selectors and verify the complete 14×14 group operation with arbitrary output targets, clean workspace, and inverse restoration.

The standalone order-two toggle must not be added to the equal-x inverse branch: that branch already includes (3,0)+(3,0)=O.
