# Reversible F17 affine addition: distinct-x branch — 2026-12-06

## Verified result

The repository now contains a genuine gate-level arithmetic circuit for the ordinary affine-addition branch on the toy curve

`y^2 = x^3 + x + 4 (mod 17)`.

It is intentionally restricted to two finite input points with `x1 != x2`. It implements the reversible XOR-output contract

`|P,Q,Z,0^88> -> |P,Q,Z XOR encode(P+Q),0^88>`.

Unlike the existing affine lookup oracle, this implementation does not read a classically precomputed point table. It computes the field arithmetic using the reversible F17 adder, variable multiplier, and Fermat inverse circuit, then reverses all intermediate computation after copying the result to the output register.

**CI verified:** [Quantum Offline Tests run 222](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47603321549) completed successfully on 6 December 2026. All three dedicated tests passed, including the complete test-and-report execution.

## Arithmetic

For distinct x coordinates:

- `dx = x2 - x1 mod 17`
- `dy = y2 - y1 mod 17`
- `slope = dy * inv(dx) mod 17`
- `x3 = slope^2 - x1 - x2 mod 17`
- `y3 = slope * (x1 - x3) - y1 mod 17`

The nonzero-denominator precondition is explicit: `x1 != x2`. The inverse is obtained from the F17 Fermat circuit, which computes `dx^15`; no inverse table is used. After copying (x3,y3) into the caller's output registers with CNOTs, the complete arithmetic network is run backward.

## Verified coverage and resources

| Measure | Verified value |
|---|---:|
| Finite points on the toy curve | 13 |
| Ordered point pairs with distinct x | 144 |
| Arbitrary output-register patterns per pair | 3 |
| Basis cases checked | 432 |
| Full inverse restoration cases | 432 |
| Total logical qubits in this construction | 119 |
| Work qubits returned to zero | 88 |
| Total X/CX/CCX gates | 9,645,950 |
| CCX gates | 6,478,700 |
| X gates | 3,167,060 |
| CX gates | 190 |
| Precomputed point-output table | None |

The three output patterns include a nonzero arbitrary initial x/y target and an initially set infinity bit. This checks XOR semantics rather than only the convenient zero-initialized output case. The original point registers remain unchanged and all 88 work bits are zero at output.

## Explicit limitations

This is **not yet a complete reversible elliptic-curve addition circuit**. It does not handle:

- either input being the point at infinity;
- equal-x inverse pairs;
- ordinary point doubling;
- doubling the order-two point (3,0).

Those are separate branches, and the branch conditions must be implemented reversibly and cleaned. The next tasks are to build and exhaustively test the doubling branch, then the equal-x exceptional branches and identity cases, and only then combine them under mutually exclusive reversible controls.

The test is an exact basis-permutation simulation of X, CNOT, and Toffoli gates. It is not a physical QPU run, a noise study, a QFT, a full Shor circuit, or a Puzzle #71 attack. F17 is a tiny educational field; the 119-qubit and 9.65-million-gate counts are specific to this deliberately inefficient toy construction and must not be extrapolated to secp256k1.
