# Reversible F13 distinct-x affine addition — 2026-12-06

## Construction

For the W=2 Eisenstein toy curve y^2=x^3+2 over F13, this circuit implements the distinct-x affine branch:

- dx = x2 - x1
- dy = y2 - y1
- m = dy * inverse(dx)
- x3 = m^2 - x1 - x2
- y3 = m * (x1 - x3) - y1

The inverse is built from the Fermat x^11 primitive. Multiplication uses the reversible multiply-accumulate primitive; modular subtraction is the exact inverse of modular addition. The arithmetic is computed, copied into an arbitrary XOR output register, and fully uncomputed.

## Verification contract

The regression checks all 288 ordered distinct-x pairs from the 19-element group, with three arbitrary output patterns per pair (864 basis cases). It verifies the affine result against the independent classical group operation, preserves both input points, clears every workspace bit, and checks full inverse restoration.

The circuit uses only X, CX, and CCX gates. It contains no phase gates, no point-result lookup table, and no selector composition yet.

## Scope boundary

This is only the finite distinct-x branch. The remaining F13 cases are identity inputs, ordinary doubling, and inverse pairs. A complete F13 point adder must add those branches, combine them with a one-hot selector, and prove the composed oracle on every ordered group pair and arbitrary output pattern before any accumulator integration. This remains a tiny toy-field experiment, not secp256k1 or a Bitcoin Puzzle #71 attack.
