# Puzzle #71 authorization-boundary evidence — 2026-12-22

## Scope

This is an evidence note on the dedicated engineering branch `puzzle71-opencl-validation-2026-12-12`. It records a scheduled candidate-search run observed on the separate `agents/continuous-development` branch. It does not modify that branch, its workflow, or its checkpoint.

No candidate search was initiated by this review.

## Fresh workflow inspection

On 2026-12-22, the workflow file was fetched from:

https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/.github/workflows/puzzle71-candidate-search.yml

The workflow still declares:

- Cron schedule: `11,41 * * * *`
- Twenty parallel `candidate-search` shards
- A direct invocation of `scripts/puzzle71_candidate_search.py`
- Per-shard count: 25,000,000 candidates
- A checkpoint-advance job that updates `state/puzzle71-checkpoint.json`

This is real secp256k1 scalar candidate enumeration and HASH160 comparison, not a fixed public-vector benchmark.

## Observed run #35

Run URL: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/50884409933

The GitHub Actions run record reported success. Its jobs endpoint showed 20 `candidate-search` jobs and one `advance-checkpoint` job, all completed successfully.

The decoded log for shard 0 (job 157064125300) records:

- Batch: 32
- Start: `0x400000000330b43ba0`
- Count: 25,000,000
- Candidates checked: 25,000,000
- Elapsed time: 1,139.5898 seconds
- Reported rate: 21,937.7176 candidates/second
- Compression modes: compressed and uncompressed
- Match found: false

The decoded checkpoint-job log (job 157080061365) reports:

`Checkpoint advanced to 0x40000000034e81a0a0; completed 14202020000 candidates.`

These are direct workflow log observations. The cumulative checkpoint is a repository-reported count, not an independently audited benchmark or proof of a match.

## Authorization assessment

The current project instruction prohibits real Puzzle #71 candidate scans absent separate explicit authorization. No such authorization is present. The continued scheduled run therefore conflicts with the current authorization boundary.

The review did not:
- Dispatch or initiate any candidate scan.
- Modify `agents/continuous-development`.
- Disable or edit its workflow.
- Cancel a run.
- Change or delete any checkpoint.
- Modify `main` or the IonQ branch.

The connected GitHub action surface available to this review did not expose a workflow disable/cancel operation. Editing the unrelated branch would violate the explicit branch-preservation constraint.

## Required owner action

Disable the `Continuous Puzzle #71 HASH160 Candidate Search` workflow in GitHub Actions before its next scheduled trigger. Preserve workflow history and checkpoint data. Do not resume scanning without separate explicit authorization.

Issue #13 contains the corresponding dated warning and run-log evidence:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13

## Engineering branch status and test limits

This note is documentation-only. No code tests were run for this note. It does not validate CPU arithmetic, OpenCL scalar multiplication, actual GPU execution, distributed fixed-vector capacity, or a puzzle solution.

The dedicated branch's existing CPU reference/CI evidence remains separate. The agent gate's successful push run #10 is:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/50509777323

That run is CPU reference/syntax verification only; it does not establish OpenCL device correctness.
