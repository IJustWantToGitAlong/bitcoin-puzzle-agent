# Pair-based Eisenstein unit selection: exact toy verification

**Status:** exact toy arithmetic and reversible-permutation verification at widths 2 and 3; no physical QPU execution.

Reference: Guang, Xiong, Chen and Gao, [How Small Can a Single Shor Run Be? Limits and Constructions for secp256k1](https://arxiv.org/abs/2611.31585), v1 (23 November 2026). The relevant construction is Section V.B.1.c, with the descriptor conversion in Appendix D.a and measurement semantics in Appendix C.

## 1. Pair-based unit selection

For the j-invariant-zero curve, the endomorphism is

\[
\phi(x,y)=(\beta x,y), \qquad \beta^2+\beta+1=0 \pmod p.
\]

The six unit images are \((\beta^j x,\;(-1)^s y)\), where \(j\in\{0,1,2\}\) and \(s\in\{0,1\}\).

The paper's x-coordinate selection needs only two table values:

\[
A=x_T,\qquad B=\beta x_T.
\]

Write the unit power as two bits \(j_0,j_1\). The reversible sequence is:

1. Controlled-swap \(A,B\) when \(j_0=1\).
2. Replace \(B\) by \(-A-B\pmod p\).
3. Controlled-swap \(A,B\) when \(j_1=1\).

Because \(\beta^2x_T=-x_T-\beta x_T\pmod p\), the first register contains:

| \(j\) | First register after selection |
|---:|---|
| 0 | \(x_T\) |
| 1 | \(\beta x_T\) |
| 2 | \(\beta^2 x_T\) |

The y coordinate is negated modulo \(p\) only when the sign bit is set. The middle affine transformation is an involution for fixed \(A\), so the full sequence has an exact inverse.

The implementation checks this identity for every field element of the two toy fields and for every residue in the width-2 and width-3 Eisenstein-ring windows. It also compares the selected affine point with direct toy-curve scalar multiplication.

**Measured logical-table effect:** the lookup payload falls from five coordinate registers \((x_T,\beta x_T,\beta^2x_T,y_T,-y_T)\) to three \((x_T,\beta x_T,y_T)\), a 40% reduction in table-payload registers. This does not include arithmetic workspace or a compiled gate cost.

## 2. Canonical descriptor conversion

For \(x=a+b\omega\in\mathbb Z[\omega]/2^W\), the paper's descriptor is \((x'',s,j)\):

- \(v\) is the common 2-adic valuation of the coordinates.
- The nonzero pair \((a/2^v,b/2^v)\bmod2\) determines the unit power \(j\).
- Rotate by \(\omega^{-j}\).
- Read the next bit of the first coordinate to choose the sign \(s\).
- Set \(x''=(-1)^s\omega^{-j}x\).

The zero residue maps to the zero descriptor. The table digit for that class is separately lifted to \(2^W\), avoiding an identity-point addition.

The script extends the clean-input map to a complete permutation on \(2W+3\) data bits, synthesizes it using the repository's X/CNOT/Toffoli permutation synthesizer, and exhaustively checks every clean input and its inverse. This is a generic correctness construction; it is not the optimized valuation/rotation circuit from the paper.

### Generic synthesized conversion baseline

| Width | Residues | Canonical representatives | Forward Toffoli | Both directions | Total qubits |
|---|---:|---:|---:|---:|---:|
| W=2 | 16 | 4 | 702 | 1,404 | 11 |
| W=3 | 64 | 12 | 7,553 | 15,106 | 15 |

The total qubit count includes the \(2W+3\) data/descriptor bits and \(2W\) clean work ancillas used by this generic multi-controlled-X synthesis. The emitted-order ASAP depths are 825 (W=2) and 8,522 (W=3), under the same all-to-all, unit-cost X/CNOT/Toffoli model used by the existing toy reports. They are not routed or hardware depths.

The paper reports **340 Toffoli gates for both conversion directions** with three descriptor qubits per window. Our generic construction is deliberately not compared as an optimized circuit: it uses extra clean work ancillas and is much more expensive. It establishes the exact toy permutation and provides a baseline to beat, not a reproduction of the 340-Toffoli result.

## 3. X-basis measurement and CZ feed-forward primitive

A separate exact three-qubit statevector test demonstrates the measurement-assisted uncomputation mechanism:

1. Prepare two data qubits in \(|++\rangle\).
2. Compute \(x_0\land x_1\) into a clean scratch qubit with Toffoli.
3. Apply \(H\) to the scratch and measure it in the computational basis, which is an X-basis measurement of the original scratch.
4. For measurement outcome \(m=1\), apply CZ to the two data qubits.

Both outcomes occur with probability \(1/2\). Without the feed-forward CZ, the \(m=1\) branch has data-state fidelity 0.25 with \(|++\rangle\); with the correction, both branches return fidelity 1.0.

This is a minimal exact demonstration of the phase correction required when a computed bit is erased by X-basis measurement. It is **not** the paper's full forward-ripple carry network, its digit-dependent deferred phase oracle, or a complete unit-orbit window.

### 3.1 Split-address QROM cleanup

The project also models the more relevant split-address method described by Long et al. in [Efficient Record-and-Replay Arithmetic for Quantum Elliptic-Curve Point Addition](https://arxiv.org/abs/2609.28882), Section 6.3.1, and implemented in their [pinned split-phase QROM source](https://github.com/jieyilong/ecdsafail-circuit-evidence/blob/d6a93d1baaa2cc472278d2b419ef41d2d4708074/experiments/10-targeted-repair/source/src/point_add/trailmix_ludicrous/qrom_split_phase.rs).

The toy simulator uses a two-bit address and one-bit QROM payload:

- Load the table bit into a scratch payload.
- Apply H and measure the payload in the X basis.
- Decode the low and high address bits into four one-hot flags.
- For measurement outcome 1, apply CZ for each table row whose payload bit is 1.
- Uncompute both decoders and verify all flags are clean.

For the test table `[1, 0, 1, 1]`, each measurement outcome has probability 1/2. Without phase fixup, the outcome-1 address state has fidelity 0.25 with the original uniform superposition; the split-address CZ network restores fidelity 1.0 and returns every decoder flag to zero. The width-2 decoder uses four Toffolis, matching the paper's fixup-cost expression

$
2\left(2^{\lfloor w/2\rfloor}+2^{\lceil w/2\rceil}\right)-4.
$

This is an exact small statevector demonstration of the split-address phase correction, not a full 16-bit-address/256-bit-payload QROM or a full point-addition circuit.

The external record-and-replay paper reports 9.56% and 12.50% reductions in mean executed Toffolis for Jump-2 and ping-pong lookup cleanup, respectively, without increasing peak width. Its fresh-input study also retains important correctness caveats: 0/100,000 sampled failures for the conservative circuit is not an all-input proof, and structured supported-input counterexamples remain. Its point-addition kernels are not complete Shor runs.

## 4. Reproduction

Run:

\`\`\`bash
python -m unittest discover -s tests -p 'test_toy_eisenstein_pair_unit_conversion.py' -v
python scripts/toy_eisenstein_pair_unit_conversion.py --width all --output reports/toy_eisenstein_pair_unit_conversion.json
\`\`\`

The generated JSON distinguishes exact toy checks, generic synthesized gate counts, a standalone AND-uncompute primitive, and split-address QROM phase correction. No candidate scalar search, private-key generation, or transaction operation is performed.

## 5. Next engineering milestone

The structured in-place valuation/rotation/sign converter is now implemented and its W=9 Toffoli count matches the paper's 340-gate figure; see the new structured-conversion reproduction report. The two-register reference arithmetic and controlled y-negation are now implemented and exhaustively tested on the toy fields; see [pair-selection-arithmetic.md](pair-selection-arithmetic.md). The paper's forward-only select_mcarry carry schedule is now ported and phase-checked on the toy fields; see [pair-selection-arithmetic.md](pair-selection-arithmetic.md). The next step is to synthesize the deferred phase function as a reversible QROM/unary-iteration phase oracle. The split-address method should also be generalized from the two-bit/one-bit toy to a small multi-bit QROM and compared against reverse lookup. Only after the complete digit layer has exact inverse, clean-ancilla, measurement-record, and phase-oracle tests should its resource counts be compared with the paper's complete unit-orbit window.
