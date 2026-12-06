# F13 affine-addition branch-domain audit — 2026-12-06

## Exhaustive result

For the W=2 toy curve

\[
y^2=x^3+2\pmod{13},
\]

the group has 19 elements including infinity. All 361 ordered point pairs are partitioned into four mutually exclusive cases:

| Branch | Ordered pairs |
|---|---:|
| Identity (either input is infinity) | 37 |
| Distinct x coordinates | 288 |
| Equal point (ordinary doubling) | 18 |
| Equal x, opposite y (inverse pair) | 18 |
| **Total** | **361** |

There are no points with y=0. This is consistent with the group having odd prime order 19: a finite point with y=0 would have order two. The ordinary distinct-x and doubling denominators were checked over all relevant pairs and are nonzero.

## Why this matters to the circuit

The affine adder needs only four branches for this specific curve: identity, distinct-x, doubling, and inverse-pair-to-infinity. Unlike the F17 group, there is no separate order-two doubling case. The distinct-x branch needs (x2-x1)^-1; doubling needs (2y1)^-1. The newly added F13 inverse XOR oracle supplies the field-inverse arithmetic primitive, but it still needs to be guarded so zero is never treated as an ordinary denominator.

## Scope

This report is a classical exhaustive domain audit. It is not a reversible point-addition circuit, does not prove reversible workspace cleanup, and is not yet connected to the measurement-assisted accumulator. The circuit milestone remains to implement the arithmetic branches, selector control, output fanout, and uncomputation, then test every point pair and arbitrary XOR-output patterns.

No secp256k1 operation, Puzzle #71 scan, QPU job, or paid compute is included.
