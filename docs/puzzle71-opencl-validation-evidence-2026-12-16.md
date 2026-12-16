# Puzzle #71 engineering and public-source evidence — 2026-12-16

## Scope and branch integrity
- Repository: IJustWantToGitAlong/bitcoin-puzzle-agent
- Required engineering branch: `puzzle71-opencl-validation-2026-12-12`
- Current GitHub compare against `main`: 39 commits ahead, 57 behind; status `diverged`; merge base `b064d9220be0003019aac1d2a6a52271326001e2`.
- Do not merge, rebase, reset, force-push, or synchronize this branch. Main and IonQ are not modified.
- Issue #13: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13
- Engineer profile: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/puzzle71-opencl-validation-2026-12-12/.github/agents/puzzle71-engineer.agent.md
- Verifier profile: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/puzzle71-opencl-validation-2026-12-12/.github/agents/puzzle71-verifier.agent.md

## Latest push-triggered CI evidence
- Commit audited: `a791cb7fbdb8cae8f6edaadf130217043ed4fafb`
- Push workflow run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/49614513655
- Run ID: 49614513655; run number 6; overall conclusion: success.
- Job `Independent CPU reference and syntax checks`: success.
- Actual steps: setup, checkout, Python setup, compilation of secp256k1/OpenCL validation scripts, eight fixed CPU secp256k1/HASH160 known-answer vectors, verification-limit statement: all succeeded.
- Job `Publish verified Copilot change to the dedicated work branch`: skipped. No eligible same-repository `copilot/*` PR targeting this branch was available.
- This workflow establishes CPU reference and syntax checks only. It is not OpenCL scalar multiplication, GPU device execution, a distributed benchmark, or a candidate search.

## Independent public-source check — 2026-12-16
The Lotterypuzzle Bitcoin Puzzle #71 record was opened and read on 2026-12-16:
https://lotterypuzzle.org/puzzles/71/
It labels #71 unsolved and address-only, records:
- P2PKH address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`
- HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`
- Interval: `0x400000000000000000` through `0x7fffffffffffffffff`
- Public key not on chain in its dated 13 Dec 2026 snapshot.
- Exact interval width: `2^70 = 1,180,591,620,717,411,303,424`.
The page says its catalog snapshot is dated 13 Dec and its live mempool line is read in the reader's browser. The page's dated unsolved/address-only status is secondary catalog evidence, not a direct raw-node query performed by this run. No current balance is asserted here.

The page also explains that HASH160 prefix matches do not indicate proximity to the target: HASH160 is not order-preserving. A prefix match is not a partial private-key recovery.

## CPU reference audit
Fetched and inspected `scripts/verify_secp256k1_hash160_reference.py` and `scripts/secp256k1_fixed_vector_benchmark.py` on the dedicated branch.
- Eight fixed public scalars: 1, 2, 3, 5, 7, 16, 0x123456789abcdef, 0xdeadbeef.
- The verifier's expected compressed SEC1 and HASH160 outputs are hard-coded constants.
- The verifier imports `scalar_mult`, `on_curve`, `G`, and `N` from the repository's own `secp256k1_fixed_vector_benchmark.py`. Therefore the constants are independent known answers, but the implementation under test is shared with that module. This is not yet an independent second-library implementation.
- Scalar zero is checked as the group identity (infinity); -1 and N are rejected by the finite public-key interface.
- No new local test execution was performed during this audit. The cited CI run is the actual execution evidence.

## OpenCL boundary
The inspected verifier and source files do not contain an OpenCL secp256k1 scalar-multiplication kernel. Existing OpenCL work hashes already-provided compressed public keys. No real OpenCL device result is recorded in run 49614513655.
Before accepting a scalar-multiplication kernel, require a written specification and tests for:
1. Field limb width/count, endianness, input/output representation.
2. Intermediate widths and carry propagation.
3. Canonical reduction modulo p = 2^256 - 2^32 - 977, including overflow bounds.
4. Point-at-infinity and exceptional addition representation.
5. Scalar range and invalid-input handling.
6. Compressed SEC1 x-coordinate and y-parity serialization.
7. Independent CPU known-answer comparisons before GPU optimization.

## PR #10 review
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10
- Still open and draft; base is `main`, head is `distributed-real-hash160-capacity-benchmark` at `dc23bf3ddc09505be9b5d319fcda984b1611186a`.
- Not eligible for approval or merge under the branch constraints.
- Fixed public scalar=1 repetition only; not candidate enumeration.
- Diff still has the artifact filename mismatch: workers write `benchmark-shard-N.json`, aggregator reads `shard-N.json`. Existing synthetic tests do not test the downloaded artifact layout.
- No workflow_dispatch benchmark was run.

## Target and method limits
Puzzle #71 supplies a P2PKH address/HASH160, not a public curve point. The interval and target facts above do not make an ordinary known-public-key ECDLP procedure applicable to the address-only target. Do not claim Shor, Pollard kangaroo, BSGS, or another ECDLP method solves this supplied HASH160 target.
No real candidate scan, interval enumeration, private-key generation/storage, wallet access, or transaction signing occurred.

## Evidence classification
### Confirmed from repository and workflow
- Exact branch comparison and merge base returned by GitHub compare.
- Successful push-triggered run 49614513655 and its job/step conclusions.
- Source code and agent-profile contents fetched from the dedicated branch.
- PR #10 base/head and diff fetched from GitHub.

### Secondary public-source evidence
- Lotterypuzzle's dated 13 Dec 2026 catalog labels #71 unsolved/address-only and repeats the target/range. It is not a raw blockchain query by this run.

### Unverified / pending
- Fresh current balance and UTXO state from raw chain data.
- Independent second-library CPU vector execution.
- OpenCL scalar multiplication and actual GPU device execution.
- Any candidate-search performance.

## Costs and safety
Cost: $0. No AWS/Braket, paid cloud, rented GPU, paid API, subscription, trial credit, QPU job, or external compute. No candidate enumeration, private-key handling, wallet access, or transaction signing.
