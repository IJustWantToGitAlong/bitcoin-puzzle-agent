# Reversible F17 variable multiplication

## Operation

The circuit implements

`|a,b,z,0000> -> |a,b,(z+a*b) mod 17,0000>`

for valid field values `a,b,z in 0..16`. The two input registers are preserved, the accumulator receives the product, and four workspace bits return to zero.

## Construction

The circuit starts from the gate-level reversible F17 adder in `scripts/reversible_f17_addition.py`. The multiplier is decomposed into binary-weighted additions:

`b = b0 + 2*b1 + 4*b2 + 8*b3 + 16*b4`.

For each multiplier bit, the corresponding number of copies of the base adder is conditionally applied. A controlled X is decomposed using the scratch bit and CCX; a controlled CCX is decomposed into three CCX gates using the scratch bit as a temporary AND workspace. The scratch bit is uncomputed after each controlled gate.

The implementation uses only X and CCX gates. It does not load a precomputed multiplication table.

## Register layout

| Register | Bits | Purpose |
|---|---:|---|
| a | 5 | First field operand, preserved |
| z | 5 | Product accumulator |
| Adder workspace | 3 | Clean internal adder ancillas |
| Controlled-gate scratch | 1 | Clean temporary control workspace |
| b | 5 | Second field operand, preserved |
| **Total** | **19** | **4 clean ancillas** |

## Verified result

The offline GitHub Actions run #208 completed successfully.

- All 289 pairs `(a,b)` in F17 were checked with accumulator initially zero.
- Four additional nonzero-accumulator cases were checked.
- The exact inverse was checked on five representative nonzero-accumulator states.
- Input registers and all four clean ancillas were verified.
- Gate counts: 104,780 X gates and 215,140 CCX gates, 319,920 total.

The circuit is correct for the tested basis-state mapping. It is deliberately a simple correctness prototype, not an efficient implementation. The large gate count is a major optimization target. The batch verifier simulates basis lanes in parallel; it does not constitute a physical quantum execution.

## What this does not do

This is not modular inversion, affine elliptic-curve point addition, a complete Shor ECDLP circuit, secp256k1 arithmetic, or a Bitcoin Puzzle #71 attack. No physical QPU job is submitted.

## Next milestone

Build modular inversion from reversible multiplication and exponentiation, with explicit handling of zero. Then integrate field addition, subtraction, multiplication, and inversion into affine point addition, including infinity, inverse-point, equal-x, and zero-y cases. Each stage must preserve inputs, clean its ancillas, and pass exhaustive comparison against the classical F17 curve implementation.
