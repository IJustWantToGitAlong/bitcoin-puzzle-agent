# Puzzle #71 engineering evidence — 2026-12-15

## Scope and branch integrity
- Repository: IJustWantToGitAlong/bitcoin-puzzle-agent
- Required engineering branch: `puzzle71-opencl-validation-2026-12-12`
- Observed branch head: `5b39e890c1d31429301c7f54ec840d4078f480bc`
- Comparison against `main` at inspection time: 38 commits ahead, 57 behind; merge base `b064d9220be0003019aac1d2a6a52271326001e2`. Branch is diverged. Do not merge, rebase, reset, or synchronize it as part of this work. Main and IonQ were not modified.
- Issue #13 remains open: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13
- Engineer and verifier custom-agent profiles were fetched and inspected. Both require the exact dedicated base branch, fixed public vectors, independent verification, no candidate scans, and no GPU claims without real-device execution.

## Latest push-triggered verification
- Run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/49363250874
- Event: push
- Head SHA: `5b39e890c1d31429301c7f54ec840d4078f480bc`
- Overall conclusion: success.
- Job `Independent CPU reference and syntax checks`: success.
  - Set up job: success
  - Checkout: success
  - Set up Python: success
  - Compile secp256k1 and OpenCL validation scripts: success
  - Run independent CPU secp256k1 and HASH160 known-answer vectors: success
  - State verification limits: success
- Job `Publish verified Copilot change to the dedicated work branch`: skipped. No eligible same-repository `copilot/*` PR targeting this dedicated branch was available.
- This is CPU known-answer and syntax evidence only. It is not OpenCL device execution.

## CPU reference contract
Inspected `scripts/verify_secp256k1_hash160_reference.py` at this branch. It contains eight fixed public scalar vectors: 1, 2, 3, 5, 7, 16, 0x123456789abcdef, and 0xdeadbeef. Each has expected compressed SEC1 output and HASH160. It also checks 0G = infinity and rejects -1 and N at the finite public-key interface.
The eight known-answer vectors and scalar-boundary checks passed in the latest workflow. No new local test run was performed by this evidence update.

## OpenCL boundary
The inspected repository contains OpenCL SHA-256, RIPEMD-160, and HASH160 validation scripts for already-provided public-key bytes. No OpenCL secp256k1 scalar-multiplication kernel was found in the inspected dedicated-branch files. No actual OpenCL device execution was recorded in run 49363250874. GPU scalar multiplication remains unimplemented/unverified.

Before any kernel is accepted, specify:
1. Field limb width/count, endianness, and exact input/output representation.
2. Maximum intermediate widths and carry propagation.
3. Canonical reduction modulo p = 2^256 - 2^32 - 977, including overflow bounds.
4. Point-at-infinity and exceptional point-addition representation.
5. Scalar input contract, including 0 and N boundaries.
6. Compressed SEC1 x-coordinate and y-parity serialization.
7. Fixed CPU vectors and edge cases before any device claim.

## PR #10 review
PR: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10
- Open, draft, head `distributed-real-hash160-capacity-benchmark`, SHA `dc23bf3ddc09505be9b5d319fcda984b1611186a`, base `main`.
- It fails the required base-branch condition; do not approve, merge, or manually dispatch.
- Its workload repeats public scalar=1; it is a bounded fixed-vector capacity benchmark, not candidate enumeration.
- Diff inspection confirms workers write `benchmark-shard-N.json`, while aggregator reads `shard-N.json`. Artifact download with `merge-multiple: true` preserves the original filenames, so this producer/consumer mismatch is a real blocker. Existing unit fixtures use the aggregator's expected names and do not test downloaded artifact naming.
- No benchmark dispatch or new PR validation was run in this update.

## Puzzle #71 target boundary
Target address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`; HASH160 `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`; interval [2^70, 2^71-1]. Address-only: no public curve point is supplied. Ordinary ECDLP claims are therefore not a solution to the supplied HASH160 target.
No candidate scalar enumeration, range scan, private-key generation/storage, wallet access, or transaction signing occurred.

## Costs
$0. No AWS/Braket, paid cloud, rented GPU, paid API, subscription, trial credit, QPU job, or external compute. No real candidate search.
