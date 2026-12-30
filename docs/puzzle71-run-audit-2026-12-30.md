# Puzzle #71 — fresh run audit — 2026-12-30

## Public-chain and puzzle status

- Target: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`
- HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`
- Key interval: `[2^70, 2^71 - 1]`
- Nominal prize: 7.1 BTC.
- Written in Bitcoin's page says its own-node check at block 982,109 (2026-12-29) found the address unspent and still unclaimed. This is a dated publisher observation, not a new local node validation.
- SATSORY's live catalog says its balance was read 2026-12-30 03:31 UTC and lists #71 at approximately 7.1019 BTC. This is an indexed balance snapshot, not an independently reproduced UTXO sum. Keep the nominal 7.1 BTC prize separate from later deposits.
- Sources: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71 ; https://satsory.com/puzzles

## Scheduled candidate-search workflow — read-only audit

The repository API reports workflow ID 455248349, name "Continuous Puzzle", path `.github/workflows/puzzle71-candidate-search.yml`, state `active`, on default branch `agents/continuous-development`:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/.github/workflows/puzzle71-candidate-search.yml

At the time of this check (2026-12-30 about 16:43 UTC):
- Latest run #70, ID 52793351115, was `in_progress`, event `schedule`, head branch `agents/continuous-development`, head SHA `02fccb2667f66ff2d979a689e65ad60c30671d20`.
- The job API showed candidate-search matrix shards actively executing the "Calculate shard from durable checkpoint" step. This is direct evidence that the scheduled candidate enumeration was running during this inspection.
- The latest persisted checkpoint file, fetched from `agents/continuous-development`, reported:
  - `completed_batches: 66`
  - `completed_candidates: 31,202,020,000`
  - `last_completed_run_number: 69`
  - `last_completed_run_id: 52713821313`
  - `updated_utc: 2026-12-30T09:04:55.108Z`
  - `status: searching`
  - `next_start_hex: 0x400000000743c90aa0`
- The 31,202,020,000 figure is repository-reported checkpoint progress. It is not independent proof that every scalar computation was correct, and run #70 had not yet updated the persisted checkpoint when inspected.

This scheduled real candidate scan is outside the user's current task constraints. This run did not start, rerun, or extend it. The available GitHub connector exposes read-only workflow/run inspection but no workflow-disable or active-run-cancel action. No files or refs on `agents/continuous-development`, `main`, or `IonQ` were changed.

Workflow run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/52793351115
Checkpoint: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/state/puzzle71-checkpoint.json

## Dedicated engineering branch and agent profiles

Confirmed branch: `puzzle71-opencl-validation-2026-12-12`, head at inspection `e2c166a9cd181f7c79e345e151f6f6b12a490074`.

Both custom-agent profiles exist on this branch and were read:
- `.github/agents/puzzle71-engineer.agent.md`: explicitly requires work on this branch, a `copilot/*` working branch and PR back to it, CPU known-answer tests first, and prohibits real range scans.
- `.github/agents/puzzle71-verifier.agent.md`: independently reviews the diff, rejects wrong PR bases, checks exceptional scalar/point cases, and only accepts OpenCL claims backed by actual device execution.

Open issue #13 continues to specify the same fixed-vector milestone. Search of open PRs for same-repository `copilot/*` heads targeting this branch returned no PR. PR #10 remains draft, based on `main`, and therefore is not eligible for approval or merge under the branch gate.

Issue #13: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13
PR #10: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10

## Verification and limits

The latest push-triggered verification associated with the dedicated branch head was run #22, ID 52567359918, conclusion `success`:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/52567359918

This establishes only the checks actually present in that workflow; it does not establish OpenCL device execution, a distributed benchmark, or candidate-search correctness. No new code test was run by this documentation-only audit. No GPU device execution or candidate scan was initiated by this audit.

## Costs and safety

No paid compute, rented GPU, paid API, cloud/QPU submission, or new candidate scan was initiated by this audit. GitHub account billing is not visible through the connected repository tools, so account-level cost cannot be certified.
