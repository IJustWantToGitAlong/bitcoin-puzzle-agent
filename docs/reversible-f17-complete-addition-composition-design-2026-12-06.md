# Complete F17 affine-addition composition design — 2026-12-06

## Status

The repository now has a coherently composed reversible XOR-output point-addition oracle, built from four mutually exclusive branches, on

`y^2 = x^3 + x + 4 (mod 17)`:

1. Identity: at least one input is the point at infinity.
2. Distinct x: ordinary affine addition using `(y2-y1)/(x2-x1)`.
3. Doubling: equal finite points with nonzero y, using `(3*x^2+1)/(2*y)`.
4. Equal-x inverse: `x1=x2` and `y1+y2=0 mod 17`, producing infinity. This branch includes the order-two point (3,0).

The classical branch partition audit covers all 196 ordered group pairs and verifies that the four predicates are disjoint and exhaustive: 27 identity, 144 distinct-x, 12 ordinary-doubling, and 13 equal-x inverse pairs.

**Composition status: verified on the complete toy group.** Quantum Offline Tests run 234 passed 588 basis cases (all 196 ordered point pairs × 3 arbitrary output patterns), exact comparison with the independent classical group law, input preservation, zero workspace, and full inverse restoration. The 158-qubit composed circuit contains 20,599,458 X/CX/CCX gates (13,832,090 CCX, 484 CX, 6,766,884 X). See `docs/reversible-f17-composed-addition-2026-12-06.md` and `reports/reversible_f17_composed_addition.json`.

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

The branch-selector oracle is implemented in `scripts/reversible_f17_branch_selectors.py`. [Run 231](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47605387665) verified 588 basis cases, one-hot selector deltas, 30 clean work qubits, and full inverse restoration. The composed implementation in `scripts/reversible_f17_composed_addition.py` uses those selectors to execute all four branches.

Naively controlling every Toffoli remains expensive: the distinct-x branch alone has 6,478,700 CCX gates and ordinary doubling has 7,346,260. The verified composition avoids that expansion. It computes each candidate unconditionally, selector-controls only the ten coordinate output copies, then reverses the candidate arithmetic. The equal-x inverse predicate is computed into a clean temporary flag and its output-infinity toggle is guarded by the finite-finite equal-x selector; this guard prevents canonical infinity coordinates `(0,0)` from being mistaken for a finite inverse pair.

## Completed integration tests

1. Selector computation and uncomputation: all 196 valid ordered group pairs, one-hot branch deltas, preserved inputs, and clean selector workspace — passed run 231.
2. Exact controlled X/CX/CCX lifting primitive and cleanup — passed run 230.
3. Common-register composition of identity, distinct-x, doubling, and equal-x inverse branches — implemented.
4. All 196 ordered group pairs under three arbitrary output patterns, including nonzero coordinates and a pre-set infinity bit — 588 cases passed run 234.
5. Exact classical output, unchanged inputs, zero workspace, and full inverse restoration — passed run 234.
6. Remaining research step: add phase-sensitive/superposition validation and assess how this toy arithmetic architecture relates to the separate Eisenstein measurement/phase-correction experiment.

## Double-toggle hazard

A separate 29-qubit order-two circuit for (3,0) is useful as an isolated minimal test. Do not apply it in addition to the equal-x inverse branch in the final composition: the latter already recognizes (3,0)+(3,0)=O, so both toggles would cancel.
