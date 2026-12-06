# Composed reversible F17 point addition — 2026-12-06

## Implementation

Implemented in `scripts/reversible_f17_composed_addition.py`.

The common reversible contract is

`|P,Q,Z,0^w> -> |P,Q,Z XOR encode(P+Q),0^w>`

for the 14-element group on `y^2 = x^3 + x + 4 (mod 17)`, with canonical infinity encoding `(0,0,1)`.

The composition performs:

1. Compute the four mutually exclusive branch selectors.
2. Run the self-guarded identity-input output oracle.
3. Compute the distinct-x arithmetic candidate, selector-control only its ten coordinate output copies, and reverse its arithmetic.
4. Compute the ordinary-doubling candidate, selector-control only its ten coordinate output copies, and reverse its arithmetic.
5. Compute the raw equal-x inverse predicate into a private flag, use the finite-finite equal-x selector to control the output-infinity toggle, and reverse the predicate circuit.
6. Reverse the selector oracle to erase every selector and selector-work bit.

The distinct-x and doubling arithmetic are deliberately not controlled gate-by-gate. Their candidate arithmetic is an unconditional reversible permutation; their output fanout alone is controlled. This avoids tripling millions of CCX gates simply to introduce a branch control.

## Register allocation

- Input P and Q coordinates: wires 0–19.
- Infinity flags: wires 20–21.
- XOR output: wires 22–32.
- Four selectors: wires 33–36.
- Selector-oracle workspace: wires 37–66.
- Identity-branch workspace: wires 67–68.
- Shared arithmetic workspace: wires 69 through the end of the underlying branch register.
- Equal-x predicate temporary: one additional wire after the shared arithmetic workspace.

The expensive branches run sequentially and uncompute before the next branch. They therefore reuse one scratch region instead of allocating separate multi-million-gate circuit workspaces. The simulator streams gate ranges and maps them into the common register rather than materializing a second flattened copy of the entire circuit.

## Required validation

The CI test in `tests/test_reversible_f17_composed_addition.py` checks:

- all 196 ordered pairs in the 14-element group;
- three arbitrary initial output patterns for every pair (588 basis cases);
- the independent classical group-law output;
- unchanged input points;
- zero workspace after the operation;
- full inverse restoration of all 588 basis inputs.

Branch counts expected by the independent reference are 27 identity, 144 distinct-x, 12 ordinary doubling, and 13 equal-x inverse pairs. The order-two point is included in the equal-x inverse branch.

## Status and limits

The implementation and CI workflow integration are committed. Quantum Offline Tests run 234 first passed, and run 236 revalidated the implementation with the explicit phase-free gate-alphabet guard. The integrated oracle was checked on all 196 ordered group pairs × 3 arbitrary output patterns (588 basis cases); all output comparisons, input-preservation checks, zero-workspace checks, and 588 full-inverse restorations passed. The circuit uses 158 qubits and 20,599,458 X/CX/CCX gates: 13,832,090 CCX, 484 CX, and 6,766,884 X. The 20 candidate output copies are selector-controlled. The final guarded validation is [run 236](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47607531243). A follow-up gate-alphabet guard rejects anything except X, CX, and CCX; there are zero phase gates. Therefore the implemented gate sequence is a phase-free computational-basis permutation, so its action extends coherently to superpositions of the validated input subspace without introducing relative phases. This is a structural gate-set guarantee, not a statevector simulation. The machine-readable result is in `reports/reversible_f17_composed_addition.json`.

This is a toy finite-field circuit experiment. It is not a secp256k1 point adder, does not implement Shor's algorithm, and does not provide a shortcut or practical search method for Bitcoin Puzzle #71.
