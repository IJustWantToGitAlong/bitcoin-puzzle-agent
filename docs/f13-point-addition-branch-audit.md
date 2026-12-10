# F13 point-addition branch partition audit

This commit adds a classical control-flow specification for the five mutually
exclusive affine-addition cases on

\[
E: y^2=x^3+2 \pmod{13}.
\]

## Exhaustive result

The curve group contains 19 elements including the point at infinity, so there
are 361 ordered input pairs. The audit classifies every pair exactly once:

| Branch | Ordered pairs |
|---|---:|
| Left identity (P = infinity) | 19 |
| Right identity (Q = infinity, P finite) | 18 |
| Distinct finite x-coordinates | 288 |
| Ordinary doubling | 18 |
| Inverse pair | 18 |
| **Total** | **361** |

Every branch result is cross-checked against the repository's classical
elliptic-curve group-law implementation. Same-x finite pairs must be either
equal (doubling) or additive inverses (infinity); otherwise the classifier
fails closed rather than silently selecting a branch.

## Why this matters

The existing reversible F13 arithmetic implements only the distinct-x branch.
This audit fixes the complete classical branch contract before attempting
reversible branch selectors. It also makes explicit that identity and inverse
cases must not enter a slope calculation, and that the doubling branch needs
its own denominator guard.

## Scope boundary

This is **not** a reversible selector, a complete point-adder, a quantum
circuit, or a QPU experiment. It is an exhaustive classical partition and
reference test. The next circuit task is to implement reversible predicates
and branch-conditioned arithmetic, then prove the composed XOR oracle on all
361 pairs and arbitrary output patterns with clean workspace and full inverse
restoration. No secp256k1 or Bitcoin Puzzle #71 search is performed.
