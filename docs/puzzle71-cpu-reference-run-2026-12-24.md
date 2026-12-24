# Puzzle #71 — CPU reference CI evidence — 2026-12-24

## Scope

This is a verification record for the dedicated engineering branch only:
`puzzle71-opencl-validation-2026-12-12`.

It records the completed push-triggered workflow for commit
`7fdbf21eacedcd6bbb12713982639ed2f8b3f9c5`.
It does not authorize or report any Puzzle #71 candidate search.

## GitHub Actions result

Workflow run #12:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/51384082012

Job: `Independent CPU reference and syntax checks`
Job ID: `158761154832`
Result: completed / success.

The decoded job log shows:

1. Python 3.12.16 setup succeeded.
2. `python -m py_compile` succeeded for:
   - `scripts/secp256k1_fixed_vector_benchmark.py`
   - `scripts/verify_secp256k1_hash160_reference.py`
   - `scripts/verify_opencl_sha256_vectors.py`
   - `scripts/verify_opencl_ripemd160.py`
   - `scripts/verify_opencl_hash160.py`
   - `scripts/benchmark_opencl_hash160.py`
3. `python scripts/verify_secp256k1_hash160_reference.py` passed all eight fixed public scalar vectors:
   - 1
   - 2
   - 3
   - 5
   - 7
   - 16
   - 0x123456789abcdef
   - 0xdeadbeef
4. The script also passed scalar-zero identity / point-at-infinity handling and rejection of -1 and N.

The publish job was skipped; no Copilot-generated implementation was published.

## Exact interpretation

- **CPU correctness:** the repository's Python reference matched its eight embedded compressed SEC1 public-key and HASH160 expected vectors in this CI run.
- **Independent implementation:** not established by this run. The vectors are checked by the repository reference; no second library comparison was performed in this workflow.
- **OpenCL device execution:** not tested. The job log explicitly states that OpenCL kernels were not executed.
- **GPU scalar multiplication:** not implemented or validated by this run.
- **Distributed fixed-vector benchmark:** not run.
- **Real Puzzle #71 candidate search:** not run by this workflow. The log explicitly says no private-key candidates were generated or tested.

## Separate scheduled-workflow safety finding

The candidate-search workflow is still reported by GitHub as active:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/.github/workflows/puzzle71-candidate-search.yml

Its source still declares cron `11,41 * * * *`, a 20-shard matrix, and invokes `scripts/puzzle71_candidate_search.py`. This is actual scalar candidate enumeration, not a fixed-vector test.

This automation did not dispatch or initiate that workflow. The connected GitHub tool surface used for this run exposed no workflow-disable or cancellation operation. The workflow resides on `agents/continuous-development`, an unrelated branch that must not be modified under the current preservation constraint. Repository-owner action is required to disable the schedule and manual dispatch while preserving branch/checkpoint history.

## Activity and cost

- This evidence file is documentation-only; no code changed.
- No tests were run by the file-writing operation.
- The recorded CI run used a GitHub-hosted runner; no paid cloud, rented GPU, paid API, subscription or QPU was intentionally invoked by this run.
- No candidate scan, private-key enumeration, BitGo system access, transaction construction or signing was initiated.

Issue: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13
