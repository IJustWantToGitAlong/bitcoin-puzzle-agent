# Complete F17 affine-addition composition design — 2026-12-06

## Status

The repository has individually verified reversible circuits for the four mutually exclusive branches of point addition on

`y^2 = x^3 + x + 4 (mod 17)`:

1. Identity: at least one input is the point at infinity.
2. Distinct x: ordinary affine addition using `(y2-y1)/(x2-x1)`.
3. Doubling: equal finite points with nonzero y, using `(3*x^2+1)/(2*y)`.
4. Equal-x inverse: `x1=x2` and `y1+y2=0 mod 17`, producing infinity. This branch includes the order-two point (3,0).

The classical branch partition audit covers all 196 ordered group pairs and verifies that the four predicates are disjoint and exhaustive: 27 identity, 144 distinct-x, 12 ordinary-doubling, and 13 equal-x inverse pairs.

**Important:** the branch circuits are not yet coherently composed. Individually passing restricted-domain tests do not prove that a combined point-addition oracle is correct.

## Canonical common interface

Use two finite-coordinate registers plus explicit infinity flags and an XOR output:

- P = (x1, y1, inf1)
- Q = (x2, y2, inf2)
- Z = (zx, zy, zinf)

Canonical encoding requires finite points to have infinity flag 0, and O to be encoded as (0,0,1). The desired reversible contract is

`|P,Q,Z,0^w> -> |P,Q,Z XOR encode(P+Q),0^w>`.

The four selectors must be computed coherently from the input registers, kept live only while their branch runs, and uncomputed afterward. They must be pairwise exclusive and cover every valid group-pair basis state.

## Controlled-gate lifting

A branch circuit currently uses X, CX, and CCX. Given a clean external selector c and a clean reusable scratch bit t, an exact controlled lift can be defined gate by gate:

- Controlled X: `CX(c, target)`.
- Controlled CX(a,target): `CCX(c, a, target)`.
- Controlled CCX(a,b,target): `CCX(a,b,t); CCX(c,t,target); CCX(a,b,t)`.

The last identity computes `a AND b` into t, applies the target flip only when c is set, then clears t. The scratch bit must be distinct from all branch wires and returned to zero after every lifted gate. This is a correctness-first generic construction, not an optimized implementation.

The reusable implementation is `scripts/reversible_controlled_gate_lifting.py`. Its truth-table, no-op, ancilla-cleanup, inverse, and wire-aliasing tests passed in [Quantum Offline Tests run 230](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47605190657).

The branch-selector half is now implemented in `scripts/reversible_f17_branch_selectors.py`. [Quantum Offline Tests run 231](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47605387665) verified 588 basis cases (196 ordered group pairs × 3 arbitrary selector patterns), one-hot selector deltas, 30 clean work qubits, and full inverse restoration. It uses the F17 modular adder and reversible equality/zero predicates, not a lookup table. It still only computes selectors; it does not execute the point-addition arithmetic branches.

Naively controlling every Toffoli is expensive: the distinct-x branch alone has 6,478,700 CCX gates and ordinary doubling has 7,346,260. A literal three-CCX lift would expand those portions to 19,436,100 and 22,038,780 CCX gates respectively, before selector logic. The next implementation should therefore fuse branch conditions into arithmetic controls where possible rather than blindly controlling every gate.

## Required integration tests

1. Test selector computation on all 196 valid ordered group pairs and prove exactly one selector is set.
2. Test selector uncomputation, preserving both input points and leaving all selector scratch zero.
3. Lift each branch under an explicit selector bit; test selector=0 as a no-op and selector=1 on every valid branch-domain input.
4. Compose the four branches in a common register layout.
5. Test all 196 ordered group pairs under several arbitrary initial output patterns, including nonzero coordinates and a pre-set infinity bit.
6. Verify exact classical output, unchanged inputs, zero workspace, and full inverse restoration.
7. Only after basis correctness, add relative-phase checks and then integrate with the Eisenstein measurement/phase-correction experiment.

## Double-toggle hazard

A separate 29-qubit order-two circuit for (3,0) is useful as an isolated minimal test. Do not apply it in addition to the equal-x inverse branch in the final composition: the latter already recognizes (3,0)+(3,0)=O, so both toggles would cancel.
