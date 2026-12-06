# Reversible F17 equal-x inverse-pair branch — 2026-12-06

## Verified result

For finite points P=(x1,y1) and Q=(x2,y2) on `y^2 = x^3 + x + 4 (mod 17)`, the equal-x exceptional case produces infinity exactly when

`x1 = x2` and `y1 + y2 = 0 mod 17`.

The circuit computes `x1 XOR x2` and `y1+y2 mod17` into clean scratch registers, applies a reversible all-zero predicate, toggles only the output infinity flag, and reverses the arithmetic and comparator. It does not use a point-output lookup table and never attempts a modular inverse.

This includes all inverse pairs and the order-two point `(3,0)` doubled to infinity.

**CI verified:** [Quantum Offline Tests run 227](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47604872561) completed successfully on 6 December 2026. The dedicated tests and direct script/report execution passed.

| Measure | Verified value |
|---|---:|
| Finite points | 13 |
| Ordered finite point pairs | 169 |
| Exceptional ordered pairs | 13 |
| Arbitrary output patterns per pair | 3 |
| Basis cases | 507 |
| Full inverse restoration cases | 507 |
| Logical qubits in shared arithmetic layout | 119 |
| Work qubits returned to zero | 88 |
| X gates | 3,400 |
| CX gates | 30 |
| CCX gates | 3,517 |
| Total gates | 6,947 |

This branch only computes the infinity flag for equal-x inverse pairs. It is not a complete affine point-addition circuit, a physical QPU run, a secp256k1 implementation, or a Puzzle #71 attack.
