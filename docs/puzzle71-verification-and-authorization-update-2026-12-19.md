# Puzzle #71 verification and authorization update — 2026-12-19

## 1. Scheduled candidate-search workflow continued

The repository's scheduled workflow run [#24 / 50491738505](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/50491738505) completed successfully on 2026-12-19.

The checkpoint commit [8126f432fd5ccda5d2537194584cfb58154e7281](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/commit/8126f432fd5ccda5d2537194584cfb58154e7281) advanced the repository checkpoint from 8,202,020,000 to 8,702,020,000 completed candidates (21 batches, 500,000,000 candidates per batch). The run jobs endpoint showed 20 successful `candidate-search` shard jobs and a successful `advance-checkpoint` job. This is actual candidate enumeration, not a fixed-vector benchmark.

The previous authorization warning remains applicable. This run was observed, not initiated by this report. No further scan was launched by the report author. The available connected GitHub tool surface did not expose a workflow-cancel or workflow-disable operation, so no claim is made that the schedule has been stopped.

## 2. CPU CI label overstates independence

The dedicated-branch workflow [run #9 / 50509723786](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/50509723786) completed successfully. Its job is named "Independent CPU reference and syntax checks" and ran:

`python scripts/verify_secp256k1_hash160_reference.py`

Inspection of that verifier shows it imports `G`, `N`, `on_curve`, and `scalar_mult` from `scripts/secp256k1_fixed_vector_benchmark.py`. The eight expected public-key/HASH160 values are hard-coded, but the arithmetic implementation under test is shared with the benchmark module. The workflow does not install or call a second independent secp256k1 implementation such as coincurve for cross-checking.

Therefore, run #9 proves the repository's CPU reference matches its fixed expected vectors and syntax checks pass. It does **not** prove independent second-library agreement. The workflow's "Independent" label should not be interpreted as independent arithmetic implementation.

The workflow file inspected was `.github/workflows/puzzle71-agent-gate.yml`. Its publish job was skipped; no Copilot PR was published by run #9. OpenCL device execution was not performed.

## 3. PR #10 scope note

PR #10 remains open and draft. Its description says each runner repeats scalar=1, while the repository benchmark module's `run_shard` implementation iterates a contiguous range of small positive public scalars starting at `1 + index * per_shard`. This discrepancy should be reconciled by reviewing the PR's exact head files and workflow before any approval. No approval or merge was made.

## 4. Repository state

The dedicated engineering branch remains separate from `main`; current compare result is 42 commits ahead and 57 behind, status `diverged`. No merge, rebase, reset, force-push, branch deletion, or changes to `main` or IonQ were performed.

## 5. Required next actions

1. Repository owner: disable the scheduled candidate-search workflow pending explicit authorization.
2. Engineering: add an actual second-library CPU comparison for all eight fixed public vectors, including compressed-key parity and HASH160.
3. Review PR #10's exact head implementation and correct its description/benchmark semantics before considering approval.
4. Keep OpenCL device execution pending until an actual supported device run is available.

## 6. Scope and cost limits

No AWS, QPU, paid cloud compute, rented GPU, paid API, subscription, billing profile, or credit-funded experiment was initiated. No new candidate scan was initiated. The workflow metadata does not establish account-level GitHub billing; cost is not certified from this evidence.
