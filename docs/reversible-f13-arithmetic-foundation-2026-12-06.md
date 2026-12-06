# Reversible F13 arithmetic foundation — 2026-12-06

## Scope

This is the first implementation step toward a reversible affine point adder for the W=2 Eisenstein toy curve

`y^2 = x^3 + 2 (mod 13)`, whose configured prime-order subgroup has order 19.

The implementation is deliberately limited to the arithmetic layer. It does **not** yet implement affine point addition, exceptional branches, or measurement-assisted phase integration.

## Implemented

File: `scripts/reversible_f13_arithmetic.py`

- Four-bit canonical field registers for values 0 through 12.
- Reversible in-place modular addition:
  `|a,z,00> -> |a,z+a mod 13,00>`.
- Reversible variable multiply-accumulate:
  `|a,b,z,000> -> |a,b,z+a*b mod 13,000>`.
- Gate alphabet restricted to X, CX, and CCX.
- Controlled modular increments are synthesized as Gray-path conditional transpositions over the 13 valid field values. No multiplication-result or point-addition lookup table is used.
- The addition network is inverted by reversing its self-inverse gate sequence. Multiply-accumulate has explicit representative inverse-restoration checks.

## Tests

File: `tests/test_reversible_f13_arithmetic.py`

- All 169 canonical addition input pairs.
- All 2,197 canonical multiply-accumulate triples.
- Clean work-register checks.
- Full addition inverse checks and representative multiply-accumulate inverse checks.
- Report scope guard to prevent classifying the arithmetic primitives as a completed point adder.

CI coverage was added to `.github/workflows/quantum-offline-tests.yml` for push and pull-request path filters. The dedicated F13 test step completed successfully in Quantum Offline Tests run #240 (run ID 47610373847). The full workflow was still running when this note was updated; this confirms the F13 test step, not the entire workflow.

## Next required work

1. Build Fermat inversion for F13 using (a^{-1}=a^{11}) for nonzero (a), with (0^{-1}=0), from the multiply-accumulate primitive and clean all intermediate powers.
2. Implement and exhaustively test distinct-x affine addition using the actual F13 arithmetic.
3. Implement ordinary doubling, equal-x inverse (including y=0 order-two doubling), and identity-input cases.
4. Compose the five mutually exclusive branches with a reversible selector and clean all selector/work registers.
5. Test every valid point pair on the 19-element curve group, multiple arbitrary output XOR patterns, input preservation, zero workspace, and full inverse restoration.
6. Only after that, connect it to the measurement-assisted accumulator and independently verify phase corrections.

## Limits

This is toy-curve circuit engineering only. It does not implement secp256k1, reveal the Puzzle #71 public key, reduce the HASH160 search interval, or provide a practical Bitcoin key search. No external compute, paid service, quantum hardware job, or candidate scan is involved.
