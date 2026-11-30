# Exact orbit-count analysis for the six-unit action

## Purpose

This note checks whether the current six-map workload contains a computationally difficult open question. It does not claim a new theorem. It records an elementary group-action calculation that explains why simply increasing the current width is unlikely to justify BOINC volunteer computing.

## The action

Let n be any positive integer and let X = (Z/nZ)^2. Define

A(a,b) = (-b, a-b) mod n.

The six transformations used by the worker are

I, -I, A, -A, A^2, -A^2.

The matrix A satisfies A^3 = I, so -A has order 6 and these six maps form a cyclic group of order 6 acting on X.

## Fixed-point counts

Burnside's orbit-counting lemma says that the number of orbits is the average, over the six group elements, of their fixed-point counts.

- I fixes all n^2 points.
- -I fixes solutions of 2a = 2b = 0 mod n. There are gcd(n,2)^2 such points.
- A and A^2 each have a fixed-point equation whose integer matrix has Smith normal form diag(1,3). Each therefore fixes gcd(n,3) points modulo n.
- -A and -A^2 each have a fixed-point equation with determinant ±1. Each therefore fixes exactly one point modulo n.

Consequently, the total number of orbits is

    O(n) = (n^2 + gcd(n,2)^2 + 2*gcd(n,3) + 2) / 6.

This is an exact formula for every positive integer modulus n. For n = 2^W, gcd(n,2)=2 and gcd(n,3)=1, so

    O(2^W) = (4^W + 8) / 6.

The current histogram is consistent with this count: one orbit of size 1, one orbit of size 3, and (4^W - 4)/6 orbits of size 6. Their total number is (4^W + 8)/6.

## Why this matters for BOINC suitability

The total orbit count can be obtained from six fixed-point calculations and a closed formula; it does not require enumerating all n^2 residue pairs. The current exhaustive worker is useful for testing the implementation and its partition/aggregation pipeline, but it is not needed to calculate the orbit count.

This does not prove that every finer question about orbit structure for every modulus is trivial. It does show that the current stated deliverable — reproducing the total count and the stated histogram for powers of two — is already explained by elementary group-action mathematics. Merely running the same enumeration at larger widths would not, by itself, create a defensible scientific objective.

## What remains unproved by this note

- This note derives the total number of orbits, not a complete classification of orbit representatives for arbitrary composite n.
- The fixed-point calculation does not establish a new result about a broader family of matrix groups or modules.
- No genuinely open research question, useful target output, or volunteer-scale computational need has yet been identified.
- The current worker's histogram for n=2^W remains supported by the user's local test evidence; this note is a mathematical derivation, not a claim that an independent code verifier has been run.

## Conclusion

Keep the current worker as a local software/BUDA engineering test. Do not submit it as a scientific BOINC Central workload. A new project should be considered only after a mathematician independently identifies and reviews a nontrivial question not settled by this fixed-point calculation, and after a pilot demonstrates that distributed computation is genuinely useful.

## References

- Burnside's lemma / orbit-counting theorem: https://math.ucla.edu/~sharifi/notes/algebra-ch04.html
- BOINC Central scientific and technical guidelines: https://boinc.berkeley.edu/central/scientist.php