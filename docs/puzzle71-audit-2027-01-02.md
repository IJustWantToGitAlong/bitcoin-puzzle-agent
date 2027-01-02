# Puzzle #71 public-status and engineering audit — 2027-01-02

## Scope and timestamp

Read-only audit performed on 2027-01-02 (America/Los_Angeles). No candidate scan was started, resumed, or dispatched by this audit. No puzzle private-key candidates were generated.

## Confirmed public-chain status

- Target: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`.
- Published HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`.
- Published inclusive range: `0x400000000000000000` through `0x7fffffffffffffffff`, i.e. [2^70, 2^71-1].
- Written in Bitcoin reports the prize unclaimed and unspent at its own-node snapshot on 2027-01-02, block 982,717. It itemizes 0.071 BTC, 0.639 BTC and 6.39 BTC as unspent funding outputs, totaling the nominal 7.1 BTC.
- SATSORY reports 7.10198782 BTC at its 2027-01-02 03:31 UTC observation. This includes additional address receipts beyond the three original prize-funding outputs. The 7.1 BTC nominal prize and the current total address balance are distinct figures.
- The address-only target does not disclose a public curve point.

Sources:
- Written in Bitcoin, Puzzle #71 and node snapshot: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71
- Written in Bitcoin, series page and node snapshot: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction
- SATSORY, 2027-01-02 03:31 UTC catalog: https://satsory.com/puzzles
- Address/HASH160 decoder reference: https://lotterypuzzle.org/tools/address/

## Engineering branch and CI

- Repository: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent
- Engineering branch: `puzzle71-opencl-validation-2026-12-12`.
- Latest branch commit observed: `3edbcb223299cf94889c17510c5cc6d72a0cb6bd` (2027-01-01T16:51:04Z).
- Issue #13 remains open: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13
- Engineer profile and verifier profile were fetched from the dedicated branch and both retain the fixed-public-vector and branch restrictions.
- No open PR with base `puzzle71-opencl-validation-2026-12-12` was found. PR #10 remains a draft against `main`, and is not eligible for approval or merge under the branch policy: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10.

Push verification run #25 completed successfully:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/53168757263

Observed job results:
- Independent CPU reference and syntax checks: success.
- Python compilation step: success.
- CPU secp256k1 + HASH160 known-answer script: success.
- Copilot publish job: skipped (no qualifying Copilot PR).
- This is CPU/static verification only. It is not OpenCL device execution, a distributed benchmark, or a puzzle search.

## Existing CPU and OpenCL scope

The CPU reference `scripts/verify_secp256k1_hash160_reference.py` contains eight fixed scalar → compressed SEC1 public-key → HASH160 vectors (1, 2, 3, 5, 7, 16, 0x123456789abcdef, 0xdeadbeef), checks scalar zero as the point at infinity, and rejects -1 and N. It imports arithmetic from `scripts/secp256k1_fixed_vector_benchmark.py`; therefore the implementation is not an independent second arithmetic library, although the expected public-key/HASH160 constants are fixed regression values.

The inspected OpenCL implementation `scripts/verify_opencl_hash160.py` runs SHA-256 and RIPEMD-160 over already-supplied compressed public keys. It does not implement scalar multiplication. No actual OpenCL device run was established by the CPU CI result above.

The next GPU milestone remains blocked on a reviewed arithmetic design and implementation covering field representation, carry/overflow, modular reduction, infinity, scalar range, point validity, and compressed SEC1 parity/output. Do not infer GPU correctness from CPU CI.

## Scheduled candidate-search workflow — safety violation

The default branch is `agents/continuous-development`. Its workflow file `.github/workflows/puzzle71-candidate-search.yml` was fetched and inspected. It is active and has a cron schedule at minutes 11 and 41 each hour. It defines 20 parallel shards, installs `coincurve==21.0.0`, runs `scripts/puzzle71_candidate_search.py` against the durable Puzzle #71 checkpoint, and writes checkpoint progress back to that branch.

Latest checkpoint fetched during this audit:
- `completed_batches`: 80
- `completed_candidates`: 38,202,020,000
- `last_completed_run_number`: 83
- `last_completed_run_id`: 53283635364
- `updated_utc`: 2027-01-02T10:43:00.154Z
- `status`: `searching`

The actual run #83 job record shows 20 shard jobs and the checkpoint-advance job all completed successfully. The scanner unit-test step ran and passed on shard 0; it was skipped on the other 19 shards:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/53283635364

The checkpoint count is repository-reported execution progress, not independent verification of every candidate calculation. It is nevertheless evidence that the scheduled workflow is doing real candidate enumeration. This conflicts with the project's explicit no-candidate-search constraint.

No search was initiated by this audit. The available connected GitHub actions expose repository/workflow reads and content writes, but no workflow-disable or run-cancel action. The workflow lives on the default branch, not the dedicated engineering branch. This audit did not modify that branch, change repository settings, cancel jobs, or touch `main` or the IonQ branch. Owner-side workflow disable/cancel is still required.

## Evidence classification

### Confirmed
- Current public trackers continue to label Puzzle #71 unclaimed.
- CPU/syntax CI run #25 passed.
- The existing OpenCL HASH160 script hashes precomputed public keys; no OpenCL scalar-multiplication implementation was found in the inspected path.
- The scheduled candidate-search workflow is active and the checkpoint records 38,202,020,000 completed candidates at its last update.

### Not established
- Independent correctness of every scheduled candidate calculation.
- OpenCL scalar-multiplication correctness or actual GPU execution.
- A second independent CPU curve library comparison.
- Any solution or private key for Puzzle #71.

### Actions in this audit
- Read-only source, branch, issue, PR, workflow and checkpoint inspection.
- Documentation only. No code changes, no test execution by this audit, no candidate scan, no paid service.
