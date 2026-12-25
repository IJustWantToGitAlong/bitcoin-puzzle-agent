# Puzzle #71 evidence refresh — 2026-12-25

## Confirmed public status (publisher observation)
- Written in Bitcoin's Puzzle #71 page was opened on 2026-12-25.
- It reports its own-node check at block 981,516 and labels Puzzle #71 unclaimed.
- It lists address 1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU and the range 2^70 through 2^71-1.
- It lists three funding outputs as unspent: 7,100,000 sats, 0.639 BTC, and 6.39 BTC.
- Important reconciliation note: those three listed amounts sum to exactly 7.1 BTC: 7,100,000 sats = 0.071 BTC, plus 0.639 BTC plus 6.39 BTC. This reconciles the table with the headline prize. The page labels all three outputs unspent at its stated snapshot. This remains a publisher-reported snapshot; raw transaction outputs were not independently retrieved in this run.

Source: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71 (accessed 2026-12-25; page states block 981,516).

## Repository engineering CI
- Dedicated branch: puzzle71-opencl-validation-2026-12-12.
- Head at inspection: 00c2becf034cc9b293954c996e2a1a5b5e349a94.
- Push workflow run #13: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/51623559258
- Job "Independent CPU reference and syntax checks": completed success.
- Retrieved job log confirms 8/8 fixed public scalar -> compressed secp256k1 public key -> HASH160 vectors passed; scalar-zero identity and out-of-range scalar rejection passed; Python compilation/syntax step passed.
- This is CPU reference evidence only. It is not an independent second-library cross-check, OpenCL device execution, distributed benchmark, or candidate search.

## Unauthorized scheduled workflow — active at inspection
- Workflow ID 455248349, name "Continuous Puzzle", state active.
- Workflow: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/workflows/puzzle71-candidate-search.yml
- Run #51: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/51815238526
- Event: schedule; head branch agents/continuous-development; head commit 1b5c6ce828b115ea4c7bcd439802c2296bc5eb29.
- At inspection, run #51 was in_progress. Seven sampled shard jobs were in_progress at the "Calculate shard from durable checkpoint" step; scanner unit tests were skipped. This workflow is the candidate-search workflow, not the fixed-vector CI.
- This activity conflicts with the current project constraint prohibiting real Puzzle #71 candidate scans. No scan was initiated by this research run.
- The available connected GitHub actions expose read operations and rerun operations but no workflow-disable or run-cancel operation. No changes were made to agents/continuous-development, main, or IonQ.

## PR #10
- Still open and draft.
- Head: distributed-real-hash160-capacity-benchmark.
- Base: main (not the required engineering branch).
- It repeats fixed scalar=1 and is a bounded address-check capacity benchmark, not a candidate search. Do not approve or merge under current branch constraints.
- PR: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10

## Limits / next safe milestone
- No actual OpenCL device execution established.
- Before any GPU scalar kernel, specify field representation, carry/overflow, modular reduction, infinity, scalar validity, and SEC1 compression; independently compare CPU vectors against a second implementation.
- Raw transaction outputs for the three listed Puzzle #71 funding payments were not fetched in this run, so the 14.129 BTC sum is a publisher-table arithmetic observation, not an independently verified current balance.
