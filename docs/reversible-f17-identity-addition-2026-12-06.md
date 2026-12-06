# Reversible F17 identity-input addition branch — 2026-12-06

## Verified result

The toy curve is `y^2 = x^3 + x + 4 (mod 17)`, with 13 finite points and the point at infinity, for 14 group elements total.

The repository now has a reversible identity-input branch using canonical point encoding: finite points carry flag 0; infinity is encoded as `(0,0,flag=1)`. It implements:

- `O + Q = Q`
- `P + O = P`
- `O + O = O`

For finite-finite inputs, this branch is deliberately a no-op so the arithmetic branches handle those cases. Two mutually exclusive condition bits are computed from the infinity flags, controlled XOR copies move the finite point into the output target, and the both-infinity condition toggles the output infinity flag. Both condition bits are uncomputed.

**CI verified:** [Quantum Offline Tests run 228](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47604924275) completed the dedicated identity-branch tests and direct report execution successfully on 6 December 2026.

| Measure | Verified value |
|---|---:|
| Group elements including infinity | 14 |
| Ordered group pairs checked | 196 |
| Pairs with at least one identity | 27 |
| Output patterns per pair | 3 |
| Basis cases | 588 |
| Full inverse restoration cases | 588 |
| Logical qubits | 35 |
| Clean work qubits | 2 |
| X gates | 8 |
| CCX gates | 25 |
| Total gates | 33 |

All input point registers were preserved, all output targets matched the expected XOR behavior, and both work qubits were zero at output. No point-output lookup table is used.

## Scope

This is an identity-only branch, not the complete point-addition circuit. Finite-finite inputs are left unchanged for other branches to handle. The implementation uses exact X/CCX basis-permutation simulation; it is not a physical QPU run, secp256k1 circuit, or Puzzle #71 attack.
