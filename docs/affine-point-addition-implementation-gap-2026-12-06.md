# Affine point-addition implementation gap and research plan — 2026-12-06

## Executive finding

The repository has meaningful reversible arithmetic building blocks, but it does **not** yet contain a reversible affine elliptic-curve point-addition arithmetic circuit.

The existing artifacts occupy three distinct levels:

| Artifact | What it really implements | What it does not implement |
|---|---|---|
| `scripts/reversible_f17_addition.py` | Gate-level in-place modular addition over F_17; valid inputs are exhaustively checked | Multiplication, inversion, or EC point addition |
| `scripts/reversible_f17_multiplication.py` | Gate-level variable multiply-accumulate over F_17, built from controlled repeated additions | Modular inversion or EC point addition |
| `scripts/reversible_f17_modular_inverse.py` | Gate-level Fermat inverse translation over F_17; all 289 inputs and full inverse checked in CI | Efficient inversion or secp256k1 field inversion |
| `scripts/reversible_f17_distinct_x_addition.py` | Arithmetic affine-addition circuit for finite points with distinct x; 432 basis cases, arbitrary XOR output patterns, and clean inverse checked in CI | Identity, inverse-pair, doubling, and order-two branches; full EC addition |
| `scripts/reversible_f17_finite_y_doubling.py` | Arithmetic ordinary-doubling branch for all 12 finite points with y != 0; 36 arbitrary-output cases and full inverse checked in CI | Identity and y=0 order-two branch; full EC addition |
| `scripts/reversible_f17_order_two_doubling.py` | Exact comparator branch for (3,0) -> infinity; 39 cases and inverse checked in CI | General equal-x inverse pairs or complete addition |
| `scripts/reversible_f17_equal_x_inverse_branch.py` | Arithmetic equal-x and y1+y2=0 predicate; all 169 ordered finite pairs × 3 output patterns and inverse checked in CI | Distinct-x arithmetic, identity handling, and full branch composition |
| `scripts/reversible_f17_identity_addition.py` | Canonical infinity-flag handling for O+Q, P+O, O+O; all 196 group pairs × 3 output patterns and inverse checked in CI | Finite-finite addition; controlled composition with arithmetic branches |
| `scripts/reversible_controlled_gate_lifting.py` | Exact selector-controlled X/CX/CCX lifting with one reusable clean ancilla; truth tables, no-op, inverse, and cleanup verified in CI run 230 | Computing branch selectors or composing the complete point-addition circuit |
| `scripts/reversible_f17_branch_selectors.py` | Reversible arithmetic one-hot selector oracle; all 196 group pairs × 3 arbitrary selector patterns and full inverse checked in CI run 231 | Executing the selected point-addition arithmetic branches |
| `scripts/toy_elliptic_curve_affine_oracle.py` | Reversible XOR lookup of precomputed affine outputs for 64 (u,v) pairs | Arithmetic derivation of the output points |
| `scripts/toy_eisenstein_point_accumulator.py` | Integrated toy Eisenstein conversion/QROM/phase cleanup plus a reversible cyclic-group-index accumulator | Reversible affine-coordinate point addition; affine addition is only a classical cross-check |

The existing tests are valuable and should remain. The distinction is important: a reversible lookup of a precomputed point is a valid reversible oracle, but it does not demonstrate that the circuit computes elliptic-curve addition from field arithmetic.

## Exact branch partition and composition hazard

The classical exhaustive audit covers all 196 ordered pairs in the 14-element group. Grouping the audited cases into mutually exclusive reversible branches gives:

| Branch | Ordered pairs | Predicate |
|---|---:|---|
| At least one identity | 27 | P=O or Q=O |
| Distinct-x arithmetic | 144 | P,Q finite and x1 != x2 |
| Ordinary doubling | 12 | P=Q finite and y != 0 |
| Equal-x inverse / infinity | 13 | P,Q finite, x1=x2, and y1+y2=0 mod 17 |
| **Total** | **196** | Exhaustive and disjoint |

The original classical audit splits the final 13 into 12 inverse pairs and one order-two doubling. The reversible equal-x circuit already covers all 13, including (3,0)+(3,0)=O. Therefore, **do not compose the standalone order-two flag-toggle circuit on top of the equal-x circuit**: it would toggle the same output flag twice for (3,0). The standalone 29-qubit circuit remains a separately verified minimal exceptional-case experiment, while the equal-x branch is the one to use in a mutually exclusive complete-addition composition.

The remaining hard step is not more formula coverage; it is coherent control. Each arithmetic branch must run only under its predicate, with its branch selector and all comparator scratch uncomputed. The current modules are individually reversible and exhaustively tested on their domains, but their separate success does not prove that their composition is correct or phase-clean.

## Local arithmetic inventory

### F_17 adder

`reversible_f17_addition.py` implements

`|x,z,0^3> -> |x,(z+x) mod 17,0^3>`

for canonical operands in 0..16. Its test exhaustively checks all 17×17 valid pairs, inverse restoration, constant translations, constant multiply-accumulate, and fixed invalid-output behavior. The implementation uses a transposition network and X/CCX gates. It is a correctness baseline, not an efficient arithmetic architecture.

### F_17 multiplier

`reversible_f17_multiplication.py` implements

`|a,b,z,0000> -> |a,b,(z+a*b) mod 17,0000>`

for canonical field inputs. It is built from controlled repeated additions and tested on all 17×17 product pairs. It preserves both inputs and clears its four work bits. It is deliberately inefficient.

### Reversible modular inversion — first baseline completed

The repository now contains `scripts/reversible_f17_modular_inverse.py`, a gate-level reversible F_17 inverse-translation circuit. For nonzero x, Fermat inversion gives

`x^{-1} = x^{15} mod 17`.

The circuit implements `|x,z,0^39> -> |x,z+inv17(x) mod 17,0^39>`, with the explicit total extension `inv17(0)=0). It computes x^2, x^4, x^8, x^3, x^7, and x^15 using six instances of the existing variable multiply-accumulate network, adds the result into z, and reverses the exponentiation network to clean every temporary register. No inverse lookup table is used.

**Verified in Quantum Offline Tests run 221:** all 289 valid (x,z) pairs passed; the complete inverse circuit restored all 289 inputs; all 39 work qubits were zero at output. The circuit uses 49 total qubits and 3,842,540 X/CX/CCX gates (2,583,430 CCX; 1,259,050 X; 60 CX). This is a correctness-first F_17 construction with deliberately enormous overhead, not an efficient inversion design.

It does not implement the secp256k1 prime-field inverse. Recent 2026 work on fast in-place inversion is specifically modulo powers of two and explicitly leaves extension to arbitrary moduli as an open direction. The local Fermat circuit remains pedagogical and small-field only; it is not a proposal for the secp256k1 inversion architecture.

## Exact affine-addition contract

Use the existing F_17 curve

`E: y^2 = x^3 + x + 4 (mod 17)`

with all 14 group elements, including infinity and the order-two point (3,0). The existing classical exhaustive tests already check all 14×14 ordered point pairs and all 14×14×14 associativity triples.

The first arithmetic-circuit interface should be an out-of-place XOR oracle:

`|P>|Q>|Z=0>|work=0> -> |P>|Q>|Z XOR encode(P+Q)>|work=0>`

The point encoding must use canonical five-bit x and y fields plus an explicit infinity flag. Inputs P and Q remain unchanged. The output target may begin in any bit pattern, so the circuit must XOR the encoded result rather than overwrite it. All work registers must return to zero. The exact inverse must restore every tested basis state.

For finite points, the arithmetic branches are:

1. **Distinct x coordinates:** `lambda=(y2-y1)/(x2-x1)`.
2. **Doubling:** when P=Q and y1 is nonzero, `lambda=(3*x1^2+1)/(2*y1)`.
3. **Inverse pair:** when x1=x2 and y1+y2=0, the result is infinity.
4. **Order-two doubling:** y1=0 and P=Q, so the result is infinity.
5. **Identity:** if either input is infinity, return the other input.

For the ordinary finite branch:

`x3=lambda^2-x1-x2 mod 17`

`y3=lambda*(x1-x3)-y1 mod 17`

The implementation must not attempt to invert a zero denominator. Branch flags, denominator-zero detection, and exceptional-point handling must themselves be reversible and uncomputed.

## New exhaustive branch audit

A new classical audit script, `scripts/toy_affine_addition_branch_audit.py`, partitions every ordered pair from the 14-element F_17 group. It checks that regular affine slope formulas agree with the independent `ToyCurve.add` reference and that no regular branch attempts to invert zero.

| Branch | Ordered input pairs |
|---|---:|
| Identity input | 27 |
| Distinct x coordinates | 144 |
| Ordinary doubling | 12 |
| Inverse pair | 12 |
| Order-two point doubled to infinity | 1 |
| **Total** | **196** |

This is a classical coverage audit, not a reversible circuit. It provides a precise checklist for the arithmetic implementation and a regression guard for exceptional-case classification. The corresponding test is `tests/test_toy_affine_addition_branch_audit.py`; the offline workflow now runs it on pushes and pull requests that touch the relevant paths.

## Recommended implementation sequence

### Milestone A — field inversion only — completed

- [x] Build the F_17 Fermat inverse-translation circuit from the existing multiply-accumulate primitive.
- [x] Preserve x and arbitrary valid initial target z.
- [x] Define x=0 as a zero contribution without claiming zero has a multiplicative inverse.
- [x] Verify all 289 (x,z) pairs, all clean-workspace conditions, and full inverse restoration.
- [x] Record gate and qubit counts in the implementation report.

### Milestone B — arithmetic affine addition — in progress

- [x] Implement the finite distinct-x branch from field arithmetic: dx, dy, inverse, slope, x3, and y3.
- [x] Verify all 144 ordered finite point pairs with distinct x, each under three arbitrary output-register patterns (432 basis cases); all 88 work qubits clean and all 432 full-inverse restorations passed in CI run 222.
- [x] Implement ordinary finite-point doubling with denominator 2*y, numerator 3*x^2+1, and the F17 Fermat inverse.
- [x] Verify all 12 finite points with y != 0 under three arbitrary output patterns (36 cases); all 98 work qubits clean and all 36 full-inverse restorations passed in CI run 223.
- [x] Implement the y=0 order-two point (3,0) doubling-to-infinity branch; all 13 affine points × 3 output patterns (39 cases) and inverse restoration passed run 227.
- [x] Implement the equal-x inverse-pair predicate x1=x2 and y1+y2=0 mod 17; all 169 ordered finite point pairs × 3 output patterns (507 cases), including all 13 exceptional ordered pairs, and inverse restoration passed run 227.
- [x] Implement identity-input handling for O+P, P+O, and O+O under canonical infinity encoding; all 196 ordered group pairs × 3 output patterns (588 cases), with both work qubits clean and full inverse restoration, passed run 228.
- [x] Implement and verify exact controlled lifting for X, CX, and CCX gates, including selector-off no-op, clean reusable ancilla, and inverse restoration (CI run 230).
- [x] Compute the four branch selectors coherently from input coordinates and infinity flags; all 196 ordered group pairs × 3 arbitrary selector patterns, one-hot selector deltas, 30 clean work qubits, and full inverse restoration passed CI run 231.
- [ ] Use the verified selector bits to control the distinct-x, ordinary-doubling, equal-x inverse (including the order-two point), and identity arithmetic branches; uncompute selectors and test all 14×14 ordered group pairs. Do not apply the standalone order-two toggle on top of the equal-x branch.
- [ ] Assert exact output encoding, unchanged input registers, clean ancillas, and inverse restoration. A correct classical point result alone is insufficient.

### Milestone C — integrate with Eisenstein selection

- Only after Milestone B is exact, replace the cyclic group-index accumulator in the integrated experiment with the affine-coordinate circuit.
- Keep the existing scalar-index accumulator as an independent cross-check.
- Do not measure/uncompute x/y payloads until the new affine arithmetic has a proven cleanup and phase-correction contract.
- Expand width only after W=2 and W=3 exhaustive tests pass under forced and seeded measurement branches.

## External circuit research: what is safe to borrow

### Luo et al., arXiv:2607.13816v3

The versioned arXiv record (v3, revised 5 September 2026) reports 835 logical qubits for secp256k1, an overall ECDLP Toffoli complexity of `1056 n^3/log2(n) + O(n^2)`, an affine point-addition upper bound of `1051 n^2 + O(n log n)` Toffolis, and modular inversion using `229 n^2 + O(n log n)` Toffolis with `2n + 6 floor(log2 n) + O(1)` logical qubits. Its concrete secp256k1 estimate is `2^30.88`, approximately 1.98 billion Toffolis. The v3 version identifier matters: older v2 summaries contain different coefficients (1008 and 217) and a different concrete count, while cached HTML for the unversioned page can show older text. Use the explicit v3 PDF as the versioned citation. These are paper resource estimates, not physical-QPU execution or a Puzzle #71 oracle.

### Long et al., arXiv:2609.28882 and evidence release v1.4.0

The technical companion studies record-and-replay EEA point-addition circuits and a windowed interface. Its separate targeted repair reports 1,419 qubits and 1,356,324.32985 mean executed Toffolis, with zero observed failures in 100,000 fresh cases. However, the same release explicitly says this is not all-input correctness: six supported schedule-counterexample points fail all 48 tested output lanes; exact denominator walks require 1,135 and 1,239 rounds, beyond the 768-round schedule; denominator 1 also violates the stated intermediate width margin.

Therefore:
- Measurement-based QROM cleanup and explicit phase accounting are relevant techniques to study.
- The reported approximate 768-round schedule is **not** a correctness template to copy.
- Zero failures in a random sample do not override retained supported-input counterexamples.
- Their resource points are single-call point-addition components, not a complete Shor computation and not a direct estimate for the address-only Puzzle #71 target.

## Why this is still not a Puzzle #71 attack

Puzzle #71 publishes a P2PKH HASH160 target, not a secp256k1 public point. A Shor ECDLP point-addition circuit expects a public curve point. This toy work is about learning how to construct and verify arithmetic primitives; it does not derive the missing public point, reduce the 2^70 address-only search interval, or produce a candidate key.

No candidate scan, paid compute, QPU job, cloud job, or pool participation is part of this plan.

## Primary references

- Luo et al., [arXiv:2607.13816v3](https://arxiv.org/abs/2607.13816v3), especially its versioned abstract and resource table.
- Long et al., [arXiv:2609.28882](https://arxiv.org/abs/2609.28882), especially Sections 6.4–6.6 and Appendix 0.D.
- ECDSA.Fail evidence [release v1.4.0](https://github.com/jieyilong/ecdsafail-circuit-evidence/releases/tag/v1.4.0), including experiments 10, 12, and 14.
- Local baseline: `scripts/reversible_f17_addition.py`, `scripts/reversible_f17_multiplication.py`, `scripts/toy_elliptic_curve.py`, `tests/test_toy_elliptic_curve_exhaustive.py`, and `scripts/toy_elliptic_curve_affine_oracle.py`.
