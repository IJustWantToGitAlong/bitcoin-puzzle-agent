# Optimized F17 point-addition composition — 2026-12-06

## New composition strategy

The first composition design proposed controlling every gate in each arithmetic branch. That is correct as a generic construction but unnecessarily expensive for the existing XOR-output arithmetic oracles.

The distinct-x and ordinary-doubling circuits each have the form

`compute candidate` → `copy ten candidate coordinate bits to output` → `reverse compute`.

The candidate computation does not need to be selector-controlled. The selector only needs to control the ten output-copy operations:

- Unconditionally compute the distinct-x candidate into its private scratch registers.
- Use the distinct-x selector to control the ten candidate-to-output copies.
- Reverse the candidate computation, restoring its scratch registers.
- Repeat for the doubling candidate with a separate scratch region and selector.
- Run the identity branch, whose own infinity-flag predicates guard its output toggles.
- Guard the equal-x inverse output toggle with the finite-finite equal-x selector. The standalone equal-x circuit assumes finite inputs; canonical infinity uses zero coordinates, so an unguarded equality predicate would falsely fire on O+O. Route the equal-x predicate into a clean temporary bit, use the selector to control the output-infinity toggle, then uncompute the temporary bit.
- Uncompute the selector oracle.

For each arithmetic branch, the ten ordinary CX output copies become ten CCX gates controlled by its selector. This is **10 controlled output copies per branch**, not a three-CCX lift of every arithmetic CCX. The expensive arithmetic still runs, but it is not tripled merely to add a selector.

## Critical precondition to verify

This optimization is valid only if each candidate arithmetic circuit is a total reversible transformation on every valid canonical input, including off-branch inputs where its denominator is zero. The current modular inverse is based on Fermat exponentiation over F17, for which zero maps to zero; the candidate is ignored when its selector is off. Separately, the equal-x inverse branch must be guarded by its finite-finite selector because the standalone predicate does not inspect infinity flags. The integrated test must prove that the compute/uncompute sequence restores every scratch bit for all 196 group pairs.

This is a design-level argument, not yet a passing integrated-circuit result. The implementation must also prove that the branch selectors are mutually exclusive and exhaustive, output XOR patterns are correct, input points are preserved, all scratch is zero, and the full inverse restores all input basis states.

## Common register plan

- P coordinates: bits 0–9; P infinity flag: bit 20.
- Q coordinates: bits 10–19; Q infinity flag: bit 21.
- XOR output: bits 22–32.
- Four branch selectors: bits 33–36.
- Selector workspace: bits 37–66.
- Identity workspace: bits 67–68.
- Distinct-x, doubling, and equal-x arithmetic each receive disjoint scratch regions.

The distinct-x and doubling candidates share the same ten-bit coordinate-output convention. Their scratch regions must not alias one another or the selector workspace. The selector-guarded equal-x inverse output needs one clean temporary bit. The equal-x inverse predicate needs one clean temporary bit if its final infinity toggle is selector-controlled.

## Acceptance gate

No claim of complete reversible point addition should be made until a single integrated circuit passes all 196 ordered pairs from the 14-element toy group, at least three arbitrary initial output patterns per pair, exact output comparison against the independent classical group law, zero-workspace checks, input-preservation checks, and full inverse restoration.

This remains a toy F17 validation. It is not a secp256k1 implementation, a Bitcoin private-key method, or evidence of progress against Puzzle #71.
