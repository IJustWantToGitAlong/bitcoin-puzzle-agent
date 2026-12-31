# Puzzle #71 — fresh public and repository audit — 2026-12-31

## Public puzzle status

- Address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`
- HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`
- Interval: `[2^70, 2^71 - 1]`
- Nominal prize: 7.1 BTC.
- Written in Bitcoin reports its own-node check at block 982,264 on 2026-12-30 as unspent and unclaimed: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71
- SATSORY's latest surfaced snapshot is timestamped 2026-12-31 03:31 UTC and lists #71 at 7.1019 BTC: https://satsory.com/puzzles
- The 7.1019 BTC is a current-balance snapshot including deposits beyond the nominal 7.1 BTC prize. It is not a raw UTXO reconciliation performed in this run.
- Another current puzzle page reports the same address and 76 transactions, but it is a third-party explorer/catalog, not a local node: https://puzzle.bumblebeam.org/puzzle/71

## Scheduled candidate-search workflow — explicit scope violation

The repository's default branch `agents/continuous-development` still contains an active scheduled workflow:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/.github/workflows/puzzle71-candidate-search.yml

The workflow runs every 30 minutes, uses 20 parallel shards, and invokes `scripts/puzzle71_candidate_search.py` to enumerate scalar candidates. This is a real candidate scan, not a fixed-vector benchmark.

Latest checkpoint fetched from the default branch at 2026-12-31 11:13:39 UTC:
- `completed_batches: 70`
- `completed_candidates: 33,202,020,000`
- `last_completed_run_number: 73`
- `last_completed_run_id: 52950921470`
- `status: searching`
- `next_start_hex: 0x4000000007bafe9ea0`
- checkpoint commit: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/commit/1fcae2c9bf6f3a4aa94dea2a599c5983c8dd699c

Actual workflow job API for run #73 shows 20 shard jobs and the checkpoint-advancement job completed successfully. The scanner unit-test step ran only on shard 0 and passed; it was skipped on the other 19 shards. This does not independently prove every candidate calculation correct.

Run #73: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/52950921470

This run did not start, rerun, or extend the candidate scan. The connected GitHub toolset available here has read and repository-content operations but no workflow-disable or active-run-cancel operation. No files or refs on `agents/continuous-development`, `main`, or `IonQ` were changed.

## Dedicated engineering branch and agents

The required branch exists: `puzzle71-opencl-validation-2026-12-12`.

Both agent profiles were fetched from that exact branch:
- Engineer: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/puzzle71-opencl-validation-2026-12-12/.github/agents/puzzle71-engineer.agent.md
- Verifier: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/puzzle71-opencl-validation-2026-12-12/.github/agents/puzzle71-verifier.agent.md

The engineer profile requires a `copilot/*` working branch and a PR back to the dedicated branch, CPU known-answer tests first, and prohibits real range scans. The verifier profile requires independent diff review and actual OpenCL-device execution before accepting GPU-correctness claims.

Issue #13 remains open and requests the fixed-vector OpenCL scalar-multiplication milestone:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13

No matching open same-repository `copilot/*` PR targeting the dedicated branch appeared in the open-PR search.

## PR #10

PR #10 remains open and draft, with base `main` and head `distributed-real-hash160-capacity-benchmark` at `4694d807bc234cffbb6bab6a70134d0c49289ba9`:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10

Its stated benchmark repeats public scalar=1 and is not a Puzzle #71 candidate scan. The current patch still has a producer/consumer artifact-name mismatch: workflow upload names are `benchmark-shard-N.json`, while the aggregator expects `shard-N.json`. The synthetic tests do not test the actual downloaded artifact filenames. Its `coincurve` dependency is unpinned. It remains ineligible for approval/merge because it targets `main`; no approval, retarget, merge, or dispatch was performed.

## Push-triggered verification

The latest confirmed push-triggered verification associated with the dedicated branch head inspected in the prior audit is run #22, ID 52567359918, conclusion success:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/52567359918

The current commit search surfaced no newer push-triggered run for that head. No new test was executed by this documentation-only audit. No OpenCL device execution was established.

## Costs and limits

No paid compute, rented GPU, paid API, QPU submission, or new candidate scan was initiated by this run. GitHub account billing is not visible through the available connection. Repository-reported candidate progress is not independent proof of search correctness.
