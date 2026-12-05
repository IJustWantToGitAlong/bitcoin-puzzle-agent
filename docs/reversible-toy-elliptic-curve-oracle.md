# Reversible toy elliptic-curve subgroup oracle

Status: an exact reversible basis-state lookup circuit has been implemented and tested in code. It is not a complete Shor algorithm or an affine-coordinate elliptic-curve point-adder.

## Toy instance

Use the curve

```text
E: y^2 = x^3 + x + 4 (mod 17)
P = (4, 2), order(P) = 7
Q = 3P = (16, 6)
```

The two-register group function used by Shor's ECDLP algorithm is

```text
f(u,v) = uP + vQ = (u + 3v)P.
```

The implementation in `scripts/toy_elliptic_curve_oracle.py` stores the group element in a compact three-bit subgroup-coordinate encoding: integer r in 0..6 denotes affine point rP. Its reversible transformation is

```text
|u,v,z> -> |u,v,z XOR encode((u + 3v) mod 7)>.
```

It synthesizes an exact X/CNOT/Toffoli-style gate list using equality controls and four clean ancillas. It checks all 512 computational-basis combinations: 3-bit u, 3-bit v, and all eight 3-bit output values. It verifies output correctness, preservation of both input registers, clean ancillas, and inverse uncomputation.

## Critical interpretation

This is a **classically precomputed lookup oracle**. The known relation Q=3P is used to build the table. It demonstrates that the small cyclic-group function can be embedded as a reversible permutation, but it does not discover d and does not yet implement a quantum algorithm that can discover d.

The output encoding is a subgroup index, not affine x/y coordinates. It is a valid encoding of the group element in this particular cyclic subgroup, but it is not a reversible affine elliptic-curve point-addition circuit. The next stronger milestone would replace the lookup with a coherent point-addition/scalar-multiplication construction whose intermediate arithmetic and workspace are explicitly uncomputed.

## Scope boundaries

- No QFT, state preparation, measurement, or classical post-processing is included.
- No secp256k1 arithmetic, Bitcoin address hashing, Puzzle #71 candidate search, or real private-key material is used.
- No physical quantum processor job is submitted.
- Gate counts from this toy lookup are not resource estimates for secp256k1.

This milestone is deliberately separated from the classical arithmetic module and the multiplicative-group Shor examples so the evidence categories remain clear.
