# Puzzle #71 — safety and engineering checkpoint — 2027-01-01

## Scope

Target address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`  
Target HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`  
Published interval: `[2^70, 2^71 - 1]`.

This update is on `puzzle71-opencl-validation-2026-12-12`. It does not alter `main`, the IonQ branch, or the continuous-development branch. No candidate scan was initiated by this update.

## Public chain status

SATSORY's page was freshly crawled on 2027-01-01 and reports 7.1019 BTC at a 03:30 UTC balance read, with Puzzle #71 still unsolved. The more precise page figure is 7.10198782 BTC. This is a third-party explorer/catalog observation, not a raw node proof from this repository.

Sources:
- https://satsory.com/puzzles/71
- https://satsory.com/puzzles
- https://lotterypuzzle.org/tools/address/

The lotterypuzzle address decoder reports P2PKH, Base58Check version 0, valid checksum, and the target HASH160. Its page identifies the puzzle as address-only. The public key is not disclosed by the address itself.

## Dedicated engineering branch and CI

- Branch head at inspection: `362d1b9937edb2d37483f514e7bebfade9a0fc22`.
- Latest push-triggered run for that exact commit: run #24, ID `53000105038`, conclusion `success`.
- Run URL: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/53000105038
- The actual job records show the independent CPU reference and syntax job passed. The Copilot publish job was skipped.
- No OpenCL scalar-multiplication device execution was performed or established by this workflow.
- The engineer and verifier custom-agent profiles are present:
  - https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/puzzle71-opencl-validation-2026-12-12/.github/agents/puzzle71-engineer.agent.md
  - https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/puzzle71-opencl-validation-2026-12-12/.github/agents/puzzle71-verifier.agent.md
- Issue #13 remains open: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13
- No qualifying same-repository `copilot/*` PR targeting the dedicated branch was found.

The existing CPU reference contains eight fixed public scalar-to-compressed-SEC1-key-to-HASH160 vectors and checks scalar zero as the point at infinity, rejecting -1 and N. The expected vectors are constants, but the arithmetic implementation is imported from the benchmark module; an independent second-library comparison is still desirable.

## Critical policy conflict: active candidate-search workflow

GitHub reports the workflow `Continuous Puzzle` (ID `455248349`) as **active**:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/workflows/puzzle71-candidate-search.yml

Read-only checkpoint from `agents/continuous-development` at 2027-01-01T16:31:24.575Z reports:
- completed batches: 77
- repository-reported completed candidates: 36,702,020,000
- latest completed run: #80, ID `53163356286`
- shard count: 20
- status: `searching`

Checkpoint URL:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/state/puzzle71-checkpoint.json

These are repository-reported workflow/checkpoint values, not independently audited computation. The workflow performs real candidate enumeration and conflicts with the explicit project rule prohibiting Puzzle #71 candidate scans. This run did not start, rerun, or extend that work.

The connected GitHub toolset available in this run exposes workflow reads and run/job inspection, but no workflow-disable or active-run-cancel action. The workflow is on the repository's default `agents/continuous-development` branch. To avoid changing an unrelated branch or bypassing the branch restriction, no attempt was made to edit that workflow from the dedicated engineering branch. Repository-owner action is required to disable the workflow and cancel active runs.

## PR #10

PR #10 remains open and draft:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10

- Base: `main`
- Head: `distributed-real-hash160-capacity-benchmark`
- It repeats fixed public scalar=1, not candidate scalars.
- Existing review notes identify an artifact filename mismatch between uploaded `benchmark-shard-*.json` files and aggregator expectations `shard-*.json`.
- It is not eligible for approval or merge under the dedicated-branch and PR-gate rules. No approval, merge, retarget, or dispatch was performed.

## Test and cost accounting

Actual result: GitHub Actions run #24 CPU reference/syntax job passed; publish job skipped.

Not run or established in this update:
- independent second-library CPU comparison
- OpenCL device execution
- distributed capacity benchmark
- any new candidate scan

No paid compute, cloud/QPU submission, paid API, or account creation was used. GitHub billing data is not available through this inspection.
