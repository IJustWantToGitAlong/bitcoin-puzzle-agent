# Puzzle #71 engineering evidence — 2026-12-14

## Repository state
- Dedicated branch: `puzzle71-opencl-validation-2026-12-12`
- Branch head observed before this report: `3cf79cc328ed94cca5189de8bd78000232d88421`.
- Branch remains separate from `main` and the IonQ work. No merge, rebase, reset, force-push, or branch deletion was performed.
- Issue #13 remains open: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13
- Engineer and verifier profiles were fetched from this branch and both retain the required base-branch, fixed-public-vector, no-scan, and independent-review constraints.
- No open PR targeting this dedicated branch was found; no Copilot implementation PR is available for review.

## CPU reference / push CI
The dedicated branch's current `scripts/verify_secp256k1_hash160_reference.py` contains eight fixed public vectors (scalars 1, 2, 3, 5, 7, 16, 0x123456789abcdef, 0xdeadbeef), each with expected compressed SEC1 key and HASH160 constants. It also checks that scalar zero maps to the point at infinity and rejects -1 and N at the finite-public-key API boundary.

A push-triggered agent verification workflow exists for the current branch head:
- Run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/49144878372
- Commit: `3cf79cc328ed94cca5189de8bd78000232d88421`
- Event/branch: `push` / `puzzle71-opencl-validation-2026-12-12`
- Result: completed, success.
- Job 1, “Independent CPU reference and syntax checks”: success.
- Job 2, “Publish verified Copilot change to the dedicated work branch”: skipped, as no eligible Copilot PR was being published.

This resolves the previous evidence gap: the corrected scalar-zero semantics did receive a successful push-triggered CPU/syntax verification on the dedicated branch. It does not establish OpenCL scalar multiplication or actual GPU execution.

## OpenCL status
Existing OpenCL code covers SHA-256 / RIPEMD-160 / HASH160 of already-compressed public keys. No OpenCL secp256k1 scalar-multiplication kernel was found in the inspected work. No actual OpenCL device execution result was found. GPU validation therefore remains pending.

Before a kernel can be accepted, document and test: field limb layout and endianness; maximum intermediate widths; carry propagation; canonical reduction for p = 2^256 - 2^32 - 977; infinity and exceptional point handling; scalar input contract; and compressed SEC1 x-coordinate/y-parity serialization. CPU known-answer tests must precede any device claim.

## PR #10 review — not eligible for approval
PR #10: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10
- Actual base: `main`; head: `distributed-real-hash160-capacity-benchmark`; same repository.
- It is draft and open. It does not target the dedicated engineering branch, so it fails the user's scope condition.
- It is a fixed public scalar=1 throughput benchmark, not a candidate search.
- Confirmed producer/consumer filename defect in the PR diff: each worker writes `benchmark-shard-N.json`; after artifact download with `merge-multiple: true`, the aggregator expects `shard-N.json`. The actual artifact layout is not covered by the current synthetic aggregation unit tests.
- Do not dispatch or approve until the PR is retargeted by its owner to the correct branch, the filename contract is corrected, and actual workflow evidence validates the downloaded artifacts. No retarget/approval/merge/dispatch was performed.

## Puzzle #71 scope
Address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`; HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`; interval: [2^70, 2^71-1]. The target supplies an address/HASH160, not a public curve point. No candidate scalar enumeration, interval scan, private-key generation/storage, wallet access, or transaction signing was performed.

## Costs and limits
- Cloud/QPU jobs: none.
- AWS/Braket, paid compute, rented GPUs, subscriptions, credits, paid APIs: none.
- Local GPU execution: not verified in this run.
- No real candidate search was performed.

## Next acceptance steps
1. Keep the dedicated branch's passing CPU reference run as the baseline.
2. Implement only a small fixed-public-scalar OpenCL scalar-multiplication prototype after its arithmetic representation and edge-case contract are fully specified.
3. Compare fixed vectors against an independently implemented CPU library/reference.
4. Execute on an actual local OpenCL device and record platform, device, driver, command, and results before claiming GPU correctness.
5. Keep PR #10 separate until its base and artifact-layout defects are corrected.
