# Reversible finite-field and affine point-arithmetic roadmap

## Status

This document is the implementation contract for the next research milestone.
The repository currently has a classical F17 curve reference and reversible
lookup oracles whose output tables are precomputed classically. Those lookup
oracles are **not** reversible field arithmetic and are **not** point-addition
circuits. This document does not claim otherwise.

The target is a gate-level reversible implementation for the toy curve

\[
E: y^2 = x^3 + x + 4 \pmod {17}.
\]

Its affine points are

\[
(0,2),(0,15),(3,0),(4,2),(4,15),(5,7),(5,10),
(13,2),(13,15),(14,5),(14,12),(16,6),(16,11),
\]

plus the point at infinity \(O\), for 14 group elements total. In particular,
\((3,0)\) is an order-two point and its doubling must return \(O\).

## Required reversible interface

Use a fixed-width encoding for each coordinate (five bits for values 0..16)
and an explicit infinity flag. For valid point encodings, the eventual
addition oracle must implement

\[
|P,Q,Z,0^a\rangle \longmapsto
|P,Q,Z \oplus \operatorname{enc}(P+Q),0^a\rangle.
\]

The point inputs must be preserved. The target register is XOR-updated, so
the operation is a permutation and is its own inverse when the point inputs
are unchanged. All workspace must return to zero. Invalid coordinate
encodings (17..31) need an explicit documented policy; they must not silently
alias valid field elements.

The first deliverable is not the full point oracle. It is a tested library of
reversible field-operation circuits with explicit register layouts, gate
counts, ancilla counts, and inverse/uncompute checks.

## Arithmetic construction order

1. **Bit-level reversible integer primitives.** Implement and exhaustively
   verify X, CNOT, and Toffoli compositions for controlled bit operations,
   carry computation, and carry uncomputation. Preserve every input register.
2. **F17 modular addition and subtraction.** Produce
   \(z \leftarrow z + x \pmod {17}\) and
   \(z \leftarrow z - x \pmod {17}\) on valid five-bit field values.
   Retain enough carry/borrow information to make the map reversible, then
   uncompute the scratch. Treat unused encodings explicitly.
3. **F17 multiplication.** Build multiplication from reversible shift/add
   and reduction, not a 17-by-17 precomputed result table. Verify all 289
   valid input pairs and all supported target-register patterns.
4. **Inverse with a zero case.** For nonzero \(x\), compute
   \(x^{-1}=x^{15}\pmod {17}\) using the multiplication circuit. For
   \(x=0\), use a separate zero flag and a defined reversible output
   convention; never attempt to divide by zero.
5. **Affine point addition.** Compute mutually exclusive cases:
   - \(O+P=P\) and \(P+O=P\);
   - equal x-coordinates and opposite y-coordinates produce \(O\);
   - equal points with \(y=0\) produce \(O\);
   - ordinary doubling uses \(\lambda=(3x_1^2+a)/(2y_1)\);
   - distinct x-coordinates use
     \(\lambda=(y_2-y_1)/(x_2-x_1)\).
   
   For the non-exceptional cases use
   \(x_3=\lambda^2-x_1-x_2\) and
   \(y_3=\lambda(x_1-x_3)-y_1\), all modulo 17.
6. **Compute-copy-uncompute.** Compute the result into temporary registers,
   XOR-copy its canonical encoding into the output target, then reverse every
   arithmetic step so all temporary registers and flags are clean.
7. **Exhaustive validation.** Compare the reversible oracle against the
   classical reference for all 14 x 14 ordered point pairs, all supported
   output-register basis patterns, input preservation, clean ancillas, and
   inverse restoration. Include the order-two point, infinity, inverse pairs,
   and ordinary doubling explicitly.

## Acceptance criteria

A milestone is complete only when the code contains actual X/CNOT/Toffoli
gate sequences for the claimed arithmetic operation; exhaustive tests verify
the corresponding reversible map; the report records gate and workspace
costs; and the inverse circuit restores every tested basis state. A Python
function that evaluates modular arithmetic, or a circuit that selects
classically precomputed outputs, does not meet this criterion.

## Scope boundary

This is a small-field engineering experiment. Even a complete F17 toy-curve
addition oracle is not a secp256k1 circuit, not a complete Shor ECDLP
implementation, and not evidence of quantum advantage. Bitcoin Puzzle #71
remains a separate address-hash search problem: its P2PKH address reveals a
HASH160 value rather than the public curve point required directly by Shor's
elliptic-curve discrete-log algorithm.
