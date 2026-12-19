# Puzzle #71 authorization-boundary update — 2026-12-19

## Scope

This is an evidence-only update on the Puzzle #71 repository's scheduled candidate-search workflow. It does not authorize, launch, extend, or endorse candidate enumeration. No candidate-search code was run by the author of this report.

## Confirmed GitHub evidence

- Checkpoint commit: [8126f432fd5ccda5d2537194584cfb58154e7281](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/commit/8126f432fd5ccda5d2537194584cfb58154e7281), created 2026-12-19 13:38:34 UTC by github-actions[bot].
- Its diff changes only `state/puzzle71-checkpoint.json`.
- The checkpoint advanced from 20 to 21 completed batches and from 8,202,020,000 to 8,702,020,000 completed candidates.
- The batch size is 500,000,000, with 20 shards of 25,000,000 each.
- The checkpoint records scheduled workflow run #24, ID `50491738505`, as the last completed run.
- [Workflow run #24](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/50491738505) completed successfully.
- The run's jobs endpoint returned 20 `candidate-search (N)` jobs and one `advance-checkpoint` job. All 20 candidate-search jobs and the checkpoint job have conclusion `success`.
- The worker steps show installation of the libsecp256k1 Python binding and execution of the step named `Calculate shard from durable checkpoint`. The unit-test step was skipped on 19 workers and passed on one worker.
- The checkpoint-advance job reports successful download of all 20 shard reports and validation of a complete contiguous batch.

## Interpretation and limits

This is evidence that the scheduled candidate-search pipeline continued after the earlier authorization warning. It is not a fixed-vector capacity benchmark. The checkpoint's completed-candidate counter is a repository-reported count; the run metadata and checkpoint prove that the workflow advanced its state, but do not independently validate every candidate computation or establish a match/no-match result.

No claim is made here about account billing, runner charges, or whether the workflow has since been disabled. The available connected GitHub operations used for this inspection expose reads and issue/file writes, but no workflow cancellation or disable action. No cancellation was attempted.

## Required control

Repository owner should disable the scheduled candidate-search workflow and prevent further scheduled dispatch until explicit, separate authorization is given. The existing authorization warning is tracked in [issue #13](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13).

## Separate BitGo track

No BitGo data or conclusions are included in this report. BitGo research remains separate under issue #12.
