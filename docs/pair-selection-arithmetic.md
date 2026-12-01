# Reversible pair-based Eisenstein unit selection

**Status: exhaustive exact toy-field verification at p=13 and p=67.**

Reference: [How Small Can a Single Shor Run Be? Limits and Constructions for secp256k1](https://arxiv.org/abs/2611.31585), Appendix D, and its public circuit implementation in [hexwin_add.py](https://github.com/a85tract/secp256k1-shor-runs/blob/main/src/o1/hexwin_add.py).

## Arithmetic identity

For a canonical table point with \(A=x_T\) and \(B=\beta x_T\), the third unit image follows from

\[
\beta^2x_T=-x_T-\beta x_T\pmod p.
\]

The unit descriptor uses \(j_0=[j=1]\), \(j_1=[j=2]\). The reversible selection is:

1. Controlled-swap \(A,B\) on \(j_0\).
2. Compute \(B\leftarrow A+B\pmod p\).
3. Compute \(B\leftarrow-B\pmod p\).
4. Controlled-swap \(A,B\) on \(j_1\).

The first register then contains \(\beta^j x_T\). The inverse swaps in the reverse order and applies the same middle arithmetic, because \(B\mapsto-A-B\) is an involution for fixed \(A\).

The sign descriptor controls \(y_T\mapsto-y_T\pmod p\). The implementation also tests the zero input explicitly, where modular negation must leave zero unchanged.

## Circuit implementation

Implementation: [pair-selection circuit](../scripts/toy_eisenstein_pair_selection.py). Regression tests: [pair-selection tests](../tests/test_toy_eisenstein_pair_selection.py). Generated resource data: [JSON report](../reports/toy_eisenstein_pair_selection.json).

The pair-selection script builds a reversible field-arithmetic circuit from:

- controlled Fredkin swaps;
- a ripple modular adder;
- modular negation using a clean nonzero flag;
- X-basis measurement of temporary carry/AND wires;
- measurement-conditioned CZ feed-forward.

This is a clear reversible reference circuit. It does **not** reproduce the paper's optimized forward-only select_mcarry gadget, which uses a specialized carry schedule and defers the measurement-dependent phase correction to a digit phase oracle. Its resource counts must not be presented as the paper's optimized counts.

## Exhaustive toy results

The toy curves use:

| Ring width | Field | Nontrivial cube root \(\beta\) | Group order |
|---:|---:|---:|---:|
| W=2 | \(\mathbb F_{13}\) | 3 | 19 |
| W=3 | \(\mathbb F_{67}\) | 37 | 73 |

For each field, the tests exhaust:

- every pair \((A,B)\in\mathbb F_p^2\) for modular addition;
- every \(x_T\in\mathbb F_p\) and all three unit powers \(j\);
- every \(y\in\mathbb F_p\) and both sign-bit values.

Each operation is tested with all measurement outcomes forced to zero, all forced to one, and eight seeded common measurement sequences. Every branch checks exact output, absence of input-dependent relative phase, and clean ancillas. Pair selection additionally checks the classical pair rule, exact inverse restoration of both data registers, and unchanged unit controls.

| Field | Modular-add Toffoli | Pair select forward | Pair select + inverse | Controlled y-negation |
|---|---:|---:|---:|---:|
| \(\mathbb F_{13}\) | 15 | 31 | 62 | 10 |
| \(\mathbb F_{67}\) | 27 | 57 | 114 | 18 |

These are logical counts for this reversible reference implementation. They are not the optimized paper gadget's cost and are not extrapolated to the 256-bit secp256k1 field.

## Reproduction

~~~bash
python -m unittest discover -s tests -p 'test_toy_eisenstein_pair_selection.py' -v
python scripts/toy_eisenstein_pair_selection.py --output reports/toy_eisenstein_pair_selection.json
~~~

## Paper forward-only measured-carry selection

The pair-selection script now also ports the paper's Appendix D forward-only select_mcarry carry schedule. It computes the pair selection in place while measuring each carry after its last use, so only a constant number of carry ancillas are live. The measurement outcomes are stored in six deferred phase records.

The tests cover both multipliers 1 and 3, every table address and unit power, and ten common-measurement branches per multiplier: forced-zero, forced-one, and eight seeded sequences.

| Field | Reference forward Toffoli | Forward-only select_mcarry Toffoli | X measurements | Deferred records | Peak live qubits |
|---|---:|---:|---:|---:|---:|
| \(\mathbb F_{13}\) | 31 | **26** | 22 | 6 | 14 |
| \(\mathbb F_{67}\) | 57 | **47** | 37 | 6 | 20 |

The forward-only circuit's output pair matches the classical unit-selection rule modulo p. The residual register may encode zero as p rather than 0; the comparison therefore uses canonical field residues. The phase mask is generally input-dependent before correction for nonzero measurement outcomes. Applying the six recorded phase functions as a direct truth-table phase mask removes all relative phase in every tested branch, and all temporary ancillas are clean.

**Important boundary:** the carry schedule is ported, but the deferred phase function is currently evaluated directly as a truth-table mask in the simulator. The paper's QROM/unary-iteration phase-oracle circuit has not yet been synthesized. The Toffoli counts above are our local toy-field port counts, not published resource estimates for the 256-bit circuit.

## Split-unary deferred-phase QROM oracle (1 December 2026)

The deferred carry phase is now synthesized as a reversible split-unary phase oracle instead of being applied only as a direct truth-table mask.

1. The low address bits are converted to a one-hot register using measured unary iteration.
2. The remaining address bits and the sign/unit descriptor are traversed by a second unary-iteration tree.
3. Each high-address/descriptor leaf applies controlled-Z gates to the one-hot entries selected by the six measured-carry phase records.
4. The one-hot register is uncomputed with the same measured unary-iteration network.

The direct bit-sliced truth table remains an independent reference. Tests cover every toy address, both sign bits, all three unit values, both multipliers, and ten common measurement branches per multiplier. The synthesized phase mask matches the independent reference up to a global phase, the input address and descriptor are restored, and all temporary ancillas are clean.

| Field | select_mcarry Toffoli | Split-unary phase-oracle Toffoli | Combined Toffoli | Phase-oracle X measurements | Combined peak live qubits |
|---|---:|---:|---:|---:|---:|
| \(\mathbb F_{13}\) | 26 | **34** | **60** | 34 | 23 |
| \(\mathbb F_{67}\) | 47 | **138** | **185** | 138 | 38 |

The phase-oracle Toffoli count follows the explicit split: two unary-iteration passes over \(L\) low address bits plus one pass over \((W-L)+3\) high address/descriptor bits, where \(L=\lfloor W/2\rfloor\) for the address register width. The measurements are the corresponding measured-uncompute operations. The combined counts include the select_mcarry data map and this one toy phase correction.

**Boundary:** this generic one-coordinate scalar-key decomposition is a reference construction, not the paper-specific phase tree. Its 34/138 Toffoli counts are local toy-circuit counts and should not be treated as a same-address comparison with the canonical-residue tree below.

## Paper-specific canonical-residue phase oracle (1 December 2026)

The Appendix D phase tree is now integrated with the existing in-place Eisenstein conversion and measured-carry three-unit selection. For every raw residue at W=2 and W=3, the runner converts \((a,b)\) to \((x'',s,j)\), performs the toy table selection, synthesizes the paper's one-hot/caterpillar phase oracle, compares it with an independent bit-sliced truth table, and applies the inverse conversion.

| Width | Raw residues | Canonical reps | Conversion forward / inverse | select_mcarry | Paper phase oracle | Combined Toffoli | Combined peak live qubits |
|---|---:|---:|---:|---:|---:|---:|---:|
| W=2 | 16 | 4 | 24 / 24 | 26 | **16** | **90** | 21 |
| W=3 | 64 | 12 | 44 / 44 | 47 | **32** | **167** | 32 |

All 16/64 raw residues pass the conversion, selection, phase, and inverse checks. Each width passes ten measurement branches (forced 0, forced 1, and eight seeded common-outcome branches); all relative phases are removed up to global phase, the descriptor/address registers remain unchanged during phase correction, the inverse restores every raw residue, and all temporary ancillas are clean.

This is the paper-specific canonical-residue tree, not the generic one-coordinate split-unary construction above. It remains a toy payload-table experiment: no sequential QROM x/y payload reads, controlled y-negation, or point-addition accumulator is included.

## Remaining gap

The next task is to integrate sequential QROM x/y payload reads, controlled y-negation, and the point-addition accumulator while merging every measurement-dependent phase record into one exact correction oracle. Then extend exhaustive toy verification to the largest feasible ring width before any secp256k1 resource extrapolation.

No physical QPU, full secp256k1 point-addition circuit, Shor ECDLP run, Puzzle #71 candidate search, private-key generation or transaction operation is included.
