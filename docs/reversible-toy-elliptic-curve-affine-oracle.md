# Reversible toy elliptic-curve oracle with affine output

This milestone extends the subgroup-coordinate lookup oracle with a second output representation: actual affine point coordinates (x,y), plus an explicit point-at-infinity flag.

## Instance and function

The toy curve is

```text
y^2 = x^3 + x + 4 (mod 17)
P = (4,2), order 7
Q = 3P = (16,6)
f(u,v) = uP + vQ = (u+3v)P
```

The circuit implements the XOR-target unitary

```text
|u,v,z> -> |u,v,z XOR encode_affine(f(u,v))>
```

The output has 11 bits: five for x, five for y, and one infinity flag. Infinity is encoded as x=0, y=0, flag=1. Finite points have flag=0.

## What is actually implemented

`scripts/toy_elliptic_curve_affine_oracle.py` builds a 64-entry table for all three-bit u and v values, classically computes the corresponding point with the already-tested F17 curve arithmetic, and synthesizes a reversible equality-controlled XOR circuit. Four clean ancillas support the six-control Toffoli ladders.

The tests exercise 384 basis cases (all 64 input pairs with six different output-register patterns), check that u and v are preserved, verify all clean ancillas return to zero, and apply the inverse gate sequence to restore each input.

## Important limitation

Although the output is encoded as affine coordinates, **the circuit does not implement affine point addition or scalar multiplication**. It selects classically precomputed output bits. The known relation Q=3P is used to construct the table; the circuit does not discover the discrete logarithm.

This is therefore a reversible affine-output lookup oracle, not yet the arithmetic oracle required for a scalable Shor ECDLP circuit. A true next step would be a reversible field-arithmetic implementation of point addition/doubling with explicit handling of infinity, equal points, inverse points, and clean workspace uncomputation.

No QFT, state preparation, measurement, or post-processing is included. Nothing here searches Bitcoin keys, implements secp256k1, estimates a viable attack, or submits a QPU job.
