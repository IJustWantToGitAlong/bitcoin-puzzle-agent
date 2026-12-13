# Puzzle #71 OpenCL validation evidence — 2026-12-13

## Scope

Target: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`  
HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`  
Interval: `[2^70, 2^71 - 1]`  
Repository work branch: `puzzle71-opencl-validation-2026-12-12`

This is a source and workflow audit. It does not execute a candidate search, generate candidate private keys, or establish GPU correctness.

## Confirmed repository state

- The dedicated branch exists.
- GitHub compare reports it is diverged from `main`: 35 commits ahead and 22 behind, with merge base `b064d9220be0003019aac1d2a6a52271326001e2`.
- No open pull request was found with this branch as either base or head on 2026-12-13.
- Issue #13 remains open and has no implementation PR.
- Engineer profile: `.github/agents/puzzle71-engineer.agent.md`.
- Independent verifier profile: `.github/agents/puzzle71-verifier.agent.md`.
- No separate `puzzle71-worker.agent.md` exists at the checked path; issue #13's worker assignment corresponds to the engineer profile.
- `.github/workflows/puzzle71-agent-gate.yml` limits the publish job to a same-repository `copilot/*` PR targeting this dedicated branch after the CPU/syntax verification job succeeds. No manual dispatch or merge was performed in this audit.

## CPU reference audit

Inspected:

- `scripts/verify_secp256k1_hash160_reference.py`
- `scripts/secp256k1_fixed_vector_benchmark.py`

The CPU verifier contains eight fixed public scalar known-answer vectors:
`1, 2, 3, 5, 7, 16, 0x123456789abcdef, 0xdeadbeef`.

For each it compares the compressed SEC1 public key and HASH160 against hard-coded expected values. It also checks that the generator is on the curve, scalar zero maps to the point at infinity, and out-of-range scalars -1 and N are rejected. Compressed SEC1 prefix is formed from y parity.

Independence limitation: the verifier imports `G`, `N`, `on_curve`, and `scalar_mult` from the same pure-Python module used by the fixed-vector benchmark. The expected outputs are separate constants, but the arithmetic implementation is shared. A stronger next step is to compare the fixed outputs against a second independently implemented/library-backed CPU reference in offline CI, without introducing secrets or scans.

## Existing OpenCL scope

Inspected:

- `scripts/verify_opencl_sha256_vectors.py`
- `scripts/verify_opencl_ripemd160.py`
- `scripts/verify_opencl_hash160.py`
- `scripts/benchmark_opencl_hash160.py`

These scripts implement/validate SHA-256 and RIPEMD-160/HASH160 on already-known compressed public keys. The end-to-end HASH160 verifier currently uses two fixed public keys. It compares GPU digest results with Python `hashlib` results; the first key additionally has a hard-coded HASH160 known answer.

These scripts do **not** implement secp256k1 scalar multiplication on OpenCL. HASH160 throughput over precomputed public keys is not scalar-candidate throughput.

No physical OpenCL device execution was verified in this audit. CPU CI and source inspection do not establish GPU correctness.

## Push workflow evidence checked

The available push-triggered runs for commit `26a33ccf493e75d10151ea2c9f5be7371725c99c` are:

- Quantum Offline Tests run 259: completed successfully; one `offline` job; no artifacts.
- Bitcoin Puzzle Research run 248: completed successfully; research, synthetic distributed benchmark, eight synthetic worker jobs, and aggregation all completed successfully. Nine artifacts were present.

GitHub artifact metadata identifies that research run's head branch as `main`, not the dedicated OpenCL branch. These results are therefore not evidence of a push-triggered OpenCL validation run on the dedicated branch. The synthetic worker artifacts are not GPU tests or candidate searches.

## PR #10 review

PR #10 remains open and draft. Its diff describes a manual eight-runner benchmark repeating only public scalar=1. It is a capacity benchmark, not a key search.

A deterministic producer/consumer filename mismatch remains in the inspected diff:
- workers write `benchmark-shard-0.json` through `benchmark-shard-7.json`;
- the aggregator opens `shard-0.json` through `shard-7.json`;
- artifact download uses `merge-multiple: true`, preserving worker filenames.

The PR's pull-request unit tests use synthetic files with the aggregator's expected names and do not exercise the actual downloaded artifact layout. No successful manual `workflow_dispatch` benchmark run was found. A prior review comment records that PR #10 targets `main`; it was not retargeted, approved, merged, or dispatched.

## Next correctness-first engineering gate

Before writing an OpenCL scalar-multiplication kernel, specify and test:

1. Exact field limb representation and byte/word order for secp256k1's prime field.
2. Maximum intermediate widths and carry propagation for every add/multiply path.
3. Canonical modular reduction for `p = 2^256 - 2^32 - 977`, including values at and above the modulus.
4. Point-at-infinity representation and exceptional point-add/doubling behavior.
5. Scalar input policy: accept only `1 <= k < N` for finite public-key derivation, and reject zero/out-of-range values at the API boundary (while testing infinity handling internally).
6. Compressed SEC1 serialization, including y parity and exact 32-byte big-endian x coordinate.
7. Fixed known-answer comparisons against an independent CPU implementation before any device execution.

Only fixed public test scalars and synthetic fixtures are in scope. OpenCL device validation remains pending until the kernel is executed on an actual local OpenCL device and its platform/device/driver details and exact results are recorded.

## Cost and safety

- Cloud/QPU jobs: none.
- Paid compute, subscriptions, trial credits, AWS/Braket: none.
- Candidate scalar enumeration or Puzzle #71 range scan: none.
- Private-key material generation/storage, wallet access, or transaction signing: none.

## Evidence references

- Issue #13: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13
- Engineer profile: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/puzzle71-opencl-validation-2026-12-12/.github/agents/puzzle71-engineer.agent.md
- Verifier profile: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/puzzle71-opencl-validation-2026-12-12/.github/agents/puzzle71-verifier.agent.md
- Agent gate: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/puzzle71-opencl-validation-2026-12-12/.github/workflows/puzzle71-agent-gate.yml
- PR #10: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10

## Newly inspected failed CI evidence

- Agent-gate run [49027364184](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/49027364184), commit `aef952eaaf690936db29beb161c6e414e5a13b08`, failed after all eight fixed-vector cases printed PASS because the then-current verifier incorrectly included scalar zero in its invalid-input list. The publish job was skipped.
- Earlier reference run [49026456124](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/49026456124), commit `c469ef23160aa1eaf357abcbf129537a611281a0`, failed for the same scalar-zero expectation.
- Current dedicated-branch source has since corrected this: scalar zero is checked as the group identity (point at infinity), while -1 and N are rejected. This matches the elliptic-curve group law. No successful push-triggered run for the corrected revision was found, so the correction remains unverified by CI.
- The documentation-only commit for this evidence file did not produce a push-triggered Actions run. No rerun was dispatched.
