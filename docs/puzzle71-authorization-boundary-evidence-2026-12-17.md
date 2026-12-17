# Puzzle #71 authorization-boundary incident note — 2026-12-17

## Summary
A repository-wide Actions audit found an active real candidate-search workflow on the unrelated branch `agents/continuous-development`. This is outside the required engineering branch and conflicts with the current instruction that no real Puzzle #71 candidate scan may run without separate, narrowly scoped authorization.

## Direct GitHub evidence
- Workflow run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/50023810247
- Run number: 14; completed successfully.
- Checkpoint commit: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/commit/abe9a7585ec918b4bff03294b8c5e4bee0a5399f
- Checkpoint parent/update changed `completed_batches` from 10 to 11 and `completed_candidates` from 3,202,020,000 to 3,702,020,000.
- The run's 20 `candidate-search (N)` jobs completed successfully; the `advance-checkpoint` job also succeeded.
- Direct job log for shard 11: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/50023810247/job/154203742850
- The log shows checkout of `agents/continuous-development`, installation of `coincurve==21.0.0`, and execution of `scripts/puzzle71_candidate_search.py --start ... --count 25000000`.
- That shard checked 25,000,000 real secp256k1 scalar candidates in 951.779574 seconds at 26,266.586 candidates/sec, checking compressed and uncompressed HASH160 forms; no match was found.
- Across 20 shards, the checkpoint advanced by 500,000,000 candidates. This is actual candidate enumeration, not a synthetic benchmark or fixed-vector test.
- The checkpoint commit is on the workflow's checked-out `agents/continuous-development` branch, not the required `puzzle71-opencl-validation-2026-12-12` engineering branch.

## Required handling
- Do not dispatch, rerun, extend, or otherwise encourage candidate-search jobs.
- Do not change `main`, the IonQ branch, or the unrelated `agents/continuous-development` branch under the current branch restrictions.
- The available GitHub connector exposed read-only workflow inspection and did not expose a safe workflow-disable/cancel action. No cancellation or workflow modification is claimed.
- A repository owner with Actions administration access must disable the scheduled candidate-search workflow on `agents/continuous-development` before another scheduled run. This is the only blocker requiring owner action.
- Continue safe CPU known-answer verification, source review, and GPU arithmetic specification only on `puzzle71-opencl-validation-2026-12-12`.

## Separate engineering CI
- The dedicated branch's push-triggered verification run 49877399347 completed successfully.
- CPU/syntax job succeeded, including eight fixed known-answer vectors.
- Copilot publication job was skipped.
- This result is not GPU device validation and is not a candidate search.

## Costs and scope
The inspected candidate-search run used GitHub-hosted Azure Linux runners. No AWS or QPU job is evidenced in this run. No additional search was launched by this audit. Cost/billing status cannot be independently established from workflow logs; no paid resource was intentionally provisioned by this audit.
