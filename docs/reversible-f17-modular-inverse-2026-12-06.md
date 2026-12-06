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

CI execution is the acceptance gate. A committed source file or a workflow trigger alone is not evidence that the circuit passed. Record the exact run and gate counts here only after the workflow completes successfully.

## Scope and limitations

- F17 is a deliberately tiny educational field. This construction does not scale to 256-bit secp256k1.
- Fermat exponentiation is a correctness-first baseline, not a competitive inversion architecture.
- The operation is a field inverse translation, not elliptic-curve affine point addition.
- No physical QPU, noise model, Bitcoin private-key computation, candidate scan, or Puzzle #71 search is involved.
- A successful test establishes correctness only for this explicitly defined finite-field operation. It does not demonstrate a cryptographic shortcut or progress toward recovering the Puzzle #71 scalar.
