# Structured in-place Eisenstein descriptor conversion

**Status: exact toy verification at W=2 and W=3; width-parametric resource replay through W=9.**

Reference: Guang, Xiong, Chen and Gao, [How Small Can a Single Shor Run Be? Limits and Constructions for secp256k1](https://arxiv.org/abs/2611.31585), current arXiv version dated 26 November 2026, Appendix D.

The paper converts the window residue in place:

\[
(a,b)\in(\mathbb Z/2^W\mathbb Z)^2
\longleftrightarrow
(x'',s,j_0,j_1),
\]

where the two descriptor bits encode \(j=0,1,2\) using \(j_0=[j=1]\), \(j_1=[j=2]\). The sign bit is \(s\). The ring relation is \(\omega^2+\omega+1=0\).

The paper reports **340 Toffoli gates for the forward and inverse conversion together at W=9**, with three persistent descriptor qubits per window. This is not 340 gates per direction.

## What was implemented

The new structured-conversion script is a small-width port of the published valuation/bit-pair construction:

1. Find the first nonzero 2-adic coordinate pair and derive the two unit bits.
2. Apply the controlled \(\omega^{-j}\) coordinate transform using controlled subtraction, Fredkin swaps and two's-complement negation.
3. Extract the sign bit immediately above the lowest set bit of the transformed first coordinate.
4. Negate both coordinates when the sign bit is set.
5. Reverse the same arithmetic and erase the three descriptor bits.

The ripple adder uses temporary carry/AND wires. These are erased by X-basis measurement, with the measurement outcome controlling a CZ phase correction. The simulator tracks the phase on every basis lane rather than checking only classical output values.

## Verification method

The bit-sliced simulator represents an equal-amplitude superposition of computational-basis inputs. Each lane represents one basis component. Crucially, one X-basis measurement outcome is shared by all lanes for each measurement operation, as it is in a single quantum execution. The phase bitmask records any input-dependent sign introduced by the measurement branch.

For each of W=2 and W=3, the test suite checks every ring residue under:

- all measurement outcomes forced to zero;
- all measurement outcomes forced to one;
- eight seeded sequences of common measurement outcomes.

Every tested branch must satisfy all of the following:

- the forward descriptor equals the independent valuation/bit-pair reference map;
- the forward phase is global (no relative phase across the input superposition);
- the inverse restores every input residue;
- the inverse leaves no relative phase;
- all descriptor and temporary ancillas are clean.

The exhaustive domains are 16 residues at W=2 and 64 residues at W=3. This is an exact toy verification, not a full general statevector simulation or a proof over all possible measurement records.

## Measured logical resources

The following are counts from this implementation, counting each CCX and temporary-AND computation as one Toffoli. Both directions are included in the rightmost column.

| W | Forward Toffoli | Inverse Toffoli | Both directions | Standalone peak qubits |
|---:|---:|---:|---:|---:|
| 2 | 24 | 24 | **48** | 12 |
| 3 | 44 | 44 | **88** | 18 |
| 4 | 65 | 65 | 130 | 24 |
| 5 | 86 | 86 | 172 | 30 |
| 6 | 107 | 107 | 214 | 36 |
| 7 | 128 | 128 | 256 | 42 |
| 8 | 149 | 149 | 298 | 48 |
| 9 | 170 | 170 | **340** | 54 |

The W=9 Toffoli count matches the paper's published 340-gate figure exactly. W=4 through W=9 are width-parametric resource counts with a zero-input round trip; they are not exhaustive checks over all residues at those widths.

The generic permutation baseline in [the earlier pair-conversion report](../reports/toy_eisenstein_pair_unit_conversion.json) used 1,404 Toffolis at W=2 and 15,106 at W=3 for both directions. The structured port uses 48 and 88, respectively. These are comparisons between two implementations of the descriptor conversion only; they do not include the point-addition core or QROM.

### Qubit accounting boundary

The circuit retains three descriptor bits: sign, [j=1], and [j=2]. The standalone port also reaches a peak of 12 qubits at W=2, 18 at W=3 and 54 at W=9 because its ripple carry workspace is allocated locally. The report separates those temporary wires from the three persistent descriptor bits.

This does **not** reproduce the paper's integrated point-addition-core peak-qubit accounting. In the paper, temporary arithmetic workspace is considered in the context of the full window/core; our isolated converter does not model workspace reuse with that core.

## Reproduction

Run:

~~~bash
python -m unittest discover -s tests -p 'test_toy_eisenstein_structured_conversion.py' -v
python scripts/toy_eisenstein_structured_conversion.py --output reports/toy_eisenstein_structured_conversion.json
~~~

The workflow runs both commands and commits the generated JSON report.

## What this does not establish

- No physical quantum hardware was used.
- No secp256k1 256-bit point-addition core was compiled or executed.
- The pair-based point selection \(D_\beta\leftarrow -D_\beta-D_x\bmod p\), controlled y-negation, QROM payload reads and deferred digit phase oracle are not yet integrated.
- No full Shor ECDLP run, private-key search, Puzzle #71 candidate search or transaction operation is performed.

**Next milestone:** the two-x-register reference selection and controlled y-negation are now implemented in [pair-selection-arithmetic.md](pair-selection-arithmetic.md). The paper's forward-only select_mcarry carry schedule is now ported and tested; see [pair-selection-arithmetic.md](pair-selection-arithmetic.md). The remaining step is to synthesize its deferred phase function as a reversible QROM/unary-iteration phase oracle, then integrate the descriptor conversion, table payload and point-addition accumulator into one exact toy window.
