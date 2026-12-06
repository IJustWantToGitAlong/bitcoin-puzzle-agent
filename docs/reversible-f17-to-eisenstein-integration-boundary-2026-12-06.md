# F17 point-adder to Eisenstein accumulator integration boundary — 2026-12-06

## Finding

The completed reversible F17 point-addition oracle is **not a drop-in replacement** for the point/index update inside `toy_eisenstein_point_accumulator.py`. The two experiments use different elliptic curves, different groups, different encodings, and different accumulator representations.

This is a concrete interface mismatch, not merely unfinished glue code.

## Side-by-side contract audit

| Property | Composed reversible F17 adder | Eisenstein accumulator |
|---|---|---|
| Curve | `y^2 = x^3 + x + 4 mod 17` | `y^2 = x^3 + 2` over F_13 (W=2) or F_67 (W=3) |
| Group | Full 14-element F17 curve group | Prime-order subgroup of 19 (W=2) or 73 (W=3) points |
| Generator | No scalar-index interface in the adder | (1,4) for W=2; (2,12) for W=3 |
| Point representation | Two 5-bit coordinates plus infinity flag | QROM table maps a canonical Eisenstein representative to affine coordinates and a group scalar |
| Accumulator | Not present; XOR output encodes P+Q | A scalar group index modulo q |
| Current update | N/A | `accumulator <- accumulator + selected_scalar mod q` |
| Phase handling | X/CX/CCX only; zero phase gates | Measurement-assisted X-basis payload reads and deferred phase correction |
| Verified domain | All 196 ordered F17 group pairs × 3 output patterns | W=2 and W=3 toy lanes, ten measurement branches, phase oracle and scalar-index update |

The Eisenstein curves are defined in `scripts/toy_eisenstein_ring_qrom.py` (`CURVES`); the current affine reference addition is a classical function in that module. The accumulator's own module explicitly describes its group-index arithmetic as a stand-in for the affine point-addition core.

## Why direct composition would be invalid

1. **Different field equations.** The F17 circuit computes on a curve with nonzero (a=1) and (b=4). The Eisenstein curves use (a=0), (b=2), and different prime fields. Reusing the F17 slope, inverse, or branch arithmetic would compute the wrong group law.
2. **Different group orders.** The F17 group has 14 elements. The Eisenstein groups have prime orders 19 and 73. A scalar register modulo 19 or 73 cannot be substituted for the F17 adder's point-coordinate registers.
3. **Different state contracts.** The F17 circuit implements `|P,Q,Z,0> -> |P,Q,Z XOR encode(P+Q),0>`. The accumulator adds a selected group scalar into a scalar-index register. There is no existing reversible scalar-to-affine conversion around that accumulator.
4. **Different phase models.** The F17 gate sequence is a phase-free classical reversible permutation. The Eisenstein path includes X-basis measurements, measurement records, and a deferred phase oracle. Passing F17 basis tests does not validate the measurement-conditioned phase correction.

The scalar-index update is not mathematically wrong: for a verified generator (G) of order (q), ((aG)+(bG)=(a+b mod q)G). It is an efficient representation of the same toy subgroup operation. What it does **not** demonstrate is a reversible affine-coordinate point adder or an integrated phase-sensitive point-addition circuit.

## Correct next implementation path

Do not wire the F17 circuit directly into the Eisenstein accumulator. Instead, build a parameterized affine-addition family for each actual Eisenstein toy curve, starting with W=2:

1. Define a canonical point encoding for F_13 coordinates (4 bits each) plus infinity.
2. Derive reversible field add, subtract, multiply-accumulate, and inversion for the actual modulus 13; do not reuse F17 constants or assume the modulus is interchangeable.
3. Implement the five mutually exclusive affine cases: identity, distinct-x, ordinary doubling, inverse pair, and y=0 order-two doubling.
4. Produce an XOR-output oracle with unchanged point inputs and all workspace uncomputed.
5. Exhaustively test every valid point pair, multiple arbitrary output patterns, and full inverse restoration against the independent `point_add` reference.
6. Separately prove the scalar/point bridge: encode every (kG), verify the point adder agrees with scalar addition modulo q for every pair, and retain the existing scalar-index accumulator as an independent reference.
7. Only after those checks pass, design the measurement boundary. Specify which point registers are measured, which information remains coherent, and how every measurement outcome contributes to the deferred phase. Re-run the existing phase oracle truth-table and branch-invariance tests with the new point-adder path actually connected.

W=3 (F_67, q=73) should follow only after W=2 is exhaustive and resource counts are understood.

## Resource and correctness gates

- Keep the current F17 oracle and its 588-case CI regression unchanged as a separate arithmetic milestone.
- Report gate counts, qubits, peak live workspace, and runtime for each modulus. Do not extrapolate these toy counts to secp256k1.
- No lookup table may stand in for the arithmetic point addition in the new path.
- Require canonical-point validation, zero-denominator avoidance, branch exclusivity, input preservation, clean workspace, arbitrary XOR-output correctness, and full inverse restoration.
- For phase integration, compare the complete lane phase mask against an independently generated truth table, report mismatches beyond lane 31, and verify that all residual phase is global after correction.
- Do not weaken tests or call a passing scalar-index cross-check an affine-circuit result.

## Puzzle #71 boundary

This integration work remains toy-curve circuit engineering. It does not expose the Puzzle #71 public key, reduce its HASH160 search space, implement secp256k1 Shor, or create a practical private-key search. No candidate scan, paid compute, AWS job, paid IBM job, BOINC work, or QPU job is part of this plan.
