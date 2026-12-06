# Reversible F17 finite-y point doubling — 2026-12-06

## Verified result

The repository now has a gate-level arithmetic circuit for ordinary affine point doubling on

`y^2 = x^3 + x + 4 (mod 17)`.

It is restricted to finite points with `y != 0`. This precondition guarantees that the denominator `2*y` is nonzero and invertible. The circuit implements

`|P,Z,0^98> -> |P,Z XOR encode(2P),0^98>`.

It computes the numerator `3*x^2+1`, denominator `2*y`, their quotient using the reversible F17 Fermat inverse, then the affine output coordinates. The result is copied into the caller's XOR target and the full arithmetic network is reversed. No point-output lookup table is used.

**CI verified:** [Quantum Offline Tests run 223](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47604652788) completed successfully on 6 December 2026. The dedicated unit tests and direct script/report execution passed.

## Exhaustive coverage

The curve has 13 affine points; one is the order-two point `(3,0)`. The remaining 12 have nonzero y and were all tested. Each was checked with three arbitrary initial output-register patterns, including nonzero x/y targets and an already-set infinity bit.

| Measure | Verified value |
|---|---:|
| Eligible finite points | 12 |
| Output patterns per point | 3 |
| Basis cases | 36 |
| Full inverse restoration cases | 36 |
| Logical qubits in the shared arithmetic layout | 119 |
| Work qubits returned to zero | 98 |
| Total X/CX/CCX gates | 10,939,434 |
| CCX gates | 7,346,260 |
| X gates | 3,592,944 |
| CX gates | 230 |
| Precomputed point-output table | None |

All 12 input points were preserved, all 36 XOR outputs matched the classical curve reference, all 98 work qubits were zero at output, and the full inverse restored all 36 initial basis states.

## Explicit limitations

This is only the ordinary finite-y doubling branch. It does not handle the identity point or `y=0`. The latter is not sent through the inverse circuit: it is handled by a separate reversible order-two branch, because doubling `(3,0)` produces the point at infinity.

The construction is an exact basis-permutation simulation of X, CNOT, and Toffoli gates. It is not a physical QPU run, a noise study, a complete Shor circuit, or a Puzzle #71 attack. F17 is a tiny educational field; the 119-qubit and 10.94-million-gate counts are not estimates for secp256k1.
