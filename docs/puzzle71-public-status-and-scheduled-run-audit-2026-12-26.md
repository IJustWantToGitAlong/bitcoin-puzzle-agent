# Puzzle #71 — public status and scheduled-run audit — 2026-12-26

## Public status snapshot
- Accessed Written in Bitcoin's Puzzle #71 page on 2026-12-26.
- The publisher says its own node checked the prize at block 981,647 and labels it unclaimed.
- Target address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`.
- Published interval: 2^70 through 2^71-1; hex endpoints `400000000000000000` through `7fffffffffffffffff`.
- The page lists three funding outputs as unspent: 7,100,000 sats (0.071 BTC), 0.639 BTC, and 6.39 BTC. These sum to 7.1 BTC. This is the publisher's own-node observation; raw txout JSON was not independently retrieved in this run.
- Source: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71 (accessed 2026-12-26; stated chain tip block 981,647).

## Dedicated-branch push verification
- Dedicated engineering branch: `puzzle71-opencl-validation-2026-12-12`.
- Push-triggered workflow run #15: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/51816970931
- Job `Independent CPU reference and syntax checks`: completed success.
- Steps for Python setup, script compilation, CPU secp256k1/HASH160 known-answer vectors, and verification-limit reporting all completed successfully.
- The separate publish-Copilot-change job was skipped; this run does not establish that a Copilot implementation PR was published.
- This is CPU/static verification only. No independent second-library comparison or actual OpenCL device execution is established.

## Scheduled candidate-search workflow — confirmed violation
- Workflow: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/workflows/puzzle71-candidate-search.yml
- Workflow ID 455248349; name `Continuous Puzzle`; configured as active on the repository default branch `agents/continuous-development`.
- Latest checkpoint fetched 2026-12-26 from `agents/continuous-development/state/puzzle71-checkpoint.json`:
  - completed_batches: 52
  - completed_candidates: 24,202,020,000
  - last_completed_run_number: 55
  - last_completed_run_id: 51966879718
  - status: searching
- Run #55: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/51966879718
- The Actions API returned 21 completed successful jobs: 20 `candidate-search` matrix shards plus `advance-checkpoint`.
- Retrieved log for shard 0 (job 160672587725) records batch 52, shard 0, 25,000,000 candidates, elapsed 1,433.94 seconds, and `match_found: false`.
- The workflow source calls `scripts/puzzle71_candidate_search.py`, uses 20 shards of 25,000,000 candidates each, and advances a durable checkpoint. This is actual candidate scalar enumeration, not a fixed-vector benchmark.
- No candidate search was initiated by this documentation/research run. The scheduled workflow remains enabled and may continue automatically.
- Available GitHub connector actions in this run expose workflow/job reads and reruns, but no workflow-disable or run-cancel operation. Per branch-preservation rules, no edits were made to `agents/continuous-development`, `main`, or IonQ. Repository-owner intervention is required to disable the schedule and stop active dispatches.

## PR #10
- Still open and draft; base `main`, head `distributed-real-hash160-capacity-benchmark`.
- It is a fixed-public-scalar=1 CPU capacity benchmark, not candidate search. It is not eligible for approval under the required dedicated-branch target. No approval or merge performed.
- PR: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10

## Limits and next safe milestone
- The CPU known-answer workflow passed, but an independent second-library cross-check is still pending.
- OpenCL scalar multiplication remains unvalidated on a physical OpenCL device.
- Next engineering work should specify field limbs, carry propagation, modular reduction, point-at-infinity handling, scalar range checks, and compressed SEC1 encoding before implementing a fixed-public-scalar kernel.
- No puzzle-range scans, private-key enumeration, wallet access, or transaction signing are authorized by this project instruction.

## Follow-up push CI for this evidence update
- The documentation commit triggered push workflow run #17: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/51973022101
- The CPU reference/syntax job completed successfully; its compile and fixed-vector test steps passed. The separate Copilot-publish job was skipped. This is not OpenCL device validation.
