# Reversible F17 order-two doubling exception — 2026-12-06

## Verified result

On the toy curve `y^2 = x^3 + x + 4 (mod 17)`, the unique affine point with y=0 is `(3,0)`. It has order two, so doubling it yields the point at infinity.

The repository implements this as a reversible equality predicate over the ten input coordinate bits. The circuit toggles only the output infinity flag for the exact point `(3,0)`; it preserves the input and all other output bits, then uncomputes its eight conjunction ancillas. It uses no point-output table.

**CI verified:** [Quantum Offline Tests run 227](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47604872561) completed successfully on 6 December 2026. The dedicated tests and direct report execution passed.

| Measure | Verified value |
|---|---:|
| Affine points checked | 13 |
| Output patterns per point | 3 |
| Basis cases | 39 |
| Full inverse restoration cases | 39 |
| Logical qubits | 29 |
| Clean comparator ancillas | 8 |
| X gates | 16 |
| CCX gates | 17 |
| Total gates | 33 |

This is an exact small-field exceptional-branch circuit, not a physical QPU result, a complete point-addition circuit, a secp256k1 implementation, or a Puzzle #71 attack.
