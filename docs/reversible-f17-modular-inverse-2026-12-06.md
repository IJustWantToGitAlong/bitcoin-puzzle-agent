# Reversible F17 modular-inverse translation prototype

## Purpose

The next arithmetic milestone after the gate-level F17 adder and variable multiply-accumulate is a genuine reversible modular-inverse operation. For the prime field F17, Fermat's little theorem gives

\[
x^{-1} = x^{15} \pmod{17}, \qquad x\ne 0.
\]

The prototype defines the total extension \(\operatorname{inv}_{17}(0)=0\), and implements the reversible translation

\[
|x,z,0^{39}\rangle \longmapsto
|x,z+\operatorname{inv}_{17}(x)\bmod17,0^{39}\rangle.
\]

This is a permutation on valid field-register basis states. It preserves the input x and target z, and it is invertible by reversing the complete gate sequence.

## Construction

The implementation reuses the existing gate-level variable multiply-accumulate circuit
\(|a,b,z\rangle\mapsto|a,b,z+ab\bmod17\rangle\). It computes the following powers in clean five-bit registers:

1. \(p_2=x^2\)
2. \(p_4=p_2^2=x^4\)
3. \(p_8=p_4^2=x^8\)
4. \(p_3=x p_2=x^3\)
5. \(p_7=p_3 p_4=x^7\)
6. \(p_{15}=p_7 p_8=x^{15}\)

For squaring, a reversible CNOT copy into a temporary multiplier register is made, used, and erased. After adding \(p_{15}\) into z with the existing F17 modular adder, the entire exponentiation network is run backward. This clears all power registers, the copy register, and the multiply-accumulate scratch qubits.

No inverse-value lookup table or hard-coded list of inverses is used. The only nontrivial primitive operations are X, CNOT, and CCX.

## Correctness obligations

The test suite checks all 289 valid \((x,z)\) pairs, including x=0, all nonzero inverses, preservation of x, exact modular translation of z, and zero workspace at output. It also applies the full inverse circuit to the complete output batch and requires exact restoration of every input basis state.

**CI verified:** [Quantum Offline Tests run 221](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47603123138) completed successfully on 6 December 2026. All four inverse-circuit unit tests passed, the direct script/report execution passed, all 289 valid (x,z) inputs matched the reference, and the full inverse restored all 289 inputs. The generated report records 49 total qubits, 39 clean work qubits, 3,842,540 total gates (2,583,430 CCX, 1,259,050 X, 60 CX), and no precomputed inverse table.

## Scope and limitations

- F17 is a deliberately tiny educational field. This construction does not scale to 256-bit secp256k1.
- Fermat exponentiation is a correctness-first baseline, not a competitive inversion architecture.
- The operation is a field inverse translation, not elliptic-curve affine point addition.
- No physical QPU, noise model, Bitcoin private-key computation, candidate scan, or Puzzle #71 search is involved.
- A successful test establishes correctness only for this explicitly defined finite-field operation. It does not demonstrate a cryptographic shortcut or progress toward recovering the Puzzle #71 scalar.

## Literature boundary

Halpenny, Sireesh, and Wallden's 19 November 2026 preprint, [*Fast, in-place, and ancilla-free quantum algorithms for integer multiplication and inversion*](https://arxiv.org/abs/2611.26605), reports subquadratic in-place arithmetic and inversion **modulo powers of two**. Its inversion construction uses a parameterized number of modular multiplications (for a 256-bit register, the paper gives 43, 27, 15, or 3 multiplication calls for 0, 8, 32, or 128 clean ancillas), but the authors explicitly leave extension to arbitrary moduli as an open direction.

That is useful research context, not a drop-in inversion for either F17 or secp256k1's prime field. The paper's stated modulus is 2^m; secp256k1 uses the odd prime 2^256 - 2^32 - 977, and this toy circuit uses the odd prime 17. The local Fermat circuit is therefore an independently testable small-prime-field baseline, not an implementation of that paper's power-of-two construction. The authors also work in an abstract gate model with exact arbitrary rotations, and note that finite-gate synthesis and practical constants remain separate resource questions.
