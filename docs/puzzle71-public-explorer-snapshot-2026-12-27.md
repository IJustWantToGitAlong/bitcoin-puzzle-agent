# Puzzle #71 — public explorer snapshot — 2026-12-27

## Current address observation
Target: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`
HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`

On 2026-12-27, the Mempool.space address page returned:
- Confirmed balance: 7.10198782 BTC (710,198,782 sats).
- Pending balance: 0 BTC.
- Confirmed UTXOs: 76.
- Pending UTXOs: 0.
- Total received: 7.10198782 BTC.
- The most recent displayed transaction is dated 2026-12-22 00:38:47 UTC and credits 0.00000666 BTC to the address.

Source: https://mempool.space/address/1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU (searched/accessed 2026-12-27; page says 50 of 76 transactions).

Independent corroborating explorer result: WalletExplorer reports the same 7.10198782 BTC balance and lists the 2026-12-22 transaction as a 0.00000666 BTC receipt:
https://www.walletexplorer.com/address/1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU (accessed 2026-12-27).

A third explorer result, AtomicWallet, reports the same total and 76 transactions:
https://bitcoin.atomicwallet.io/address/1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU (accessed 2026-12-27).

## Interpretation and correction
- The nominal puzzle prize remains 7.1 BTC; the address's current reported total is 7.10198782 BTC, which is 0.00198782 BTC above the nominal prize.
- Therefore, the previously documented three prize-funding outputs (0.071 + 0.639 + 6.390 BTC) must not be described as the address's complete current UTXO set. The live explorer currently reports 76 confirmed UTXOs.
- The three outputs describe the originally listed prize funding, not all subsequent small deposits/donations.
- The explorer pages are third-party indexers, not a raw independently validated Bitcoin Core node snapshot. This is a fresh cross-explorer observation, not a claim of cryptographic proof from locally verified blocks.
- The page reports the address balance but does not expose the public curve point. The target remains address/HASH160-only in the available evidence.

## Engineering status
The dedicated engineering branch remains `puzzle71-opencl-validation-2026-12-12` at commit `e79cd5177eed6e07b36442bee1868c63c64b0220` at the time of inspection.
Push workflow run #18 completed successfully:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/51973083119
Actual jobs: CPU reference/syntax job succeeded; Copilot publication job was skipped. Logs show the hosted runner was Azure-based GitHub-hosted compute. This run establishes CPU/static checks only, not actual OpenCL device execution.

## Candidate-search workflow boundary
The default branch is `agents/continuous-development`. Its workflow `.github/workflows/puzzle71-candidate-search.yml` is reported active by the GitHub Actions workflow endpoint and its source explicitly schedules real candidate scalar enumeration every half hour, with 20 shards. This is outside the authorized task scope.
Workflow source:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/.github/workflows/puzzle71-candidate-search.yml
Workflow ID: 455248349.
No scan was initiated by this evidence update. The available connector in this run supports workflow reads but did not expose disable/cancel actions. No unrelated branch was modified.

## Limits
- No CPU test was executed by this documentation-only update.
- No OpenCL device execution was performed.
- No real candidate scan or private-key enumeration was initiated by this update.
- Current reported balance is an explorer snapshot and may change; re-check before making time-sensitive claims.


## Later scheduled-run inspection — 2026-12-27 10:37 UTC
After the initial documentation commit, the GitHub Actions API was queried for the latest scheduled runs. The newest completed scheduled run returned was run #59, ID 52093240259, created 2026-12-27 10:13:18 UTC and completed 10:37:45 UTC:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/52093240259

The run had 20 `candidate-search` matrix jobs and one `advance-checkpoint` job; all 21 completed successfully. The job-step record shows each shard ran the `Calculate shard from durable checkpoint` step and uploaded its result. Shard 0 also ran the scanner unit tests successfully. This is direct Actions evidence of the real-search workflow executing, not merely a scheduled workflow definition.

The latest checkpoint fetched from `agents/continuous-development/state/puzzle71-checkpoint.json` after run #59 reports:
- `completed_batches: 56`
- `completed_candidates: 26,202,020,000`
- `last_completed_run_number: 59`
- `last_completed_run_id: 52093240259`
- `status: searching`
- `next_start_hex: 0x400000000619c318a0`

The workflow remains active (workflow ID 455248349) and schedules at minutes 11 and 41 each hour. This is a confirmed authorization-boundary violation. This run did not start, rerun, cancel, or modify the scanner workflow or its default branch. The available GitHub connector did not expose disable/cancel operations.


## Fresh scheduled-run and public-source refresh — 2026-12-28 08:11 Pacific

### Confirmed repository checkpoint (default branch only; read-only inspection)
Fetched `state/puzzle71-checkpoint.json` from `agents/continuous-development`. It currently reports:
- `completed_batches: 60`
- `completed_candidates: 28,202,020,000`
- `last_completed_run_number: 63`
- `last_completed_run_id: 52269099218`
- `updated_utc: 2026-12-28T10:10:47.886Z`
- `status: searching`
- `next_start_hex: 0x400000000690f8aca0`

This is a repository-reported progress checkpoint, not a proof that every candidate computation is correct or independently audited. It is evidence that the scheduled candidate-search process has continued beyond the December 27 checkpoint. The workflow source fetched from the default branch schedules at minutes 11 and 41 each hour, has 20 shards of 25,000,000 candidates each, and writes the checkpoint after all shards succeed. It installs `coincurve==21.0.0` and enumerates scalar candidates. This is not the authorized fixed-vector validation task.

Workflow source: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/.github/workflows/puzzle71-candidate-search.yml
Checkpoint: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/state/puzzle71-checkpoint.json

No search was started, rerun, cancelled, or modified by this update. The connected GitHub tool set exposes workflow reads/log retrieval and reruns, but no workflow disable or run-cancel action. I did not modify `agents/continuous-development`, `main`, or `IonQ` because the owner explicitly restricted engineering changes to the dedicated validation branch.

### Fresh public Puzzle #71 source check
On 2026-12-28, Written in Bitcoin reported its own-node check at block 981,947 and still lists Puzzle #71 as unclaimed with a nominal 7.1 BTC prize. Its page says the puzzle is address-only and gives the interval from 2^70 to 2^71.
Source: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71

SATSORY's catalog, updated 2026-12-28 03:31 UTC, reports a current address balance of 7.1019 BTC for #71 and labels it address-only. This is consistent with the prior 7.10198782 BTC explorer snapshot, but it is a different third-party source, not a raw locally validated UTXO set.
Source: https://satsory.com/puzzles

Interpretation: retain the distinction between nominal puzzle prize (7.1 BTC) and address balance including later unsolicited deposits (reported approximately 7.1019 BTC). The fresh Written in Bitcoin status is unclaimed at block 981,947. No new raw Esplora JSON or locally validated block/UTXO proof was retrieved in this run.

### Branch and issue review
The dedicated branch `puzzle71-opencl-validation-2026-12-12` exists. Issue #13 remains open and explicitly requires the engineer agent to target that branch, audit the CPU reference, specify field arithmetic and exceptional cases, and compare fixed public vectors before GPU claims. The open PR search did not show a Copilot PR targeting this branch; PR #10 remains a draft benchmark PR with base `main`, so it is not eligible for approval or merge under the branch gate.

Issue #13: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13
PR #10: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/pull/10

### Tests and limits
This is a documentation/evidence refresh only. No code tests were run. No CPU scalar-vector test was run in this update; no OpenCL device execution was run; no distributed benchmark was run; no candidate scan was initiated by this update. The last documented CPU CI result remains the prior push run #18; it is not a test of this documentation change.


## Fresh scheduled-run and public-source check — 2026-12-29 08:45 America/Los_Angeles

### Puzzle address observation
SATSORY's live Puzzle #71 page was opened on 2026-12-29. It reports a balance read at 2026-12-29 03:30 UTC: 7.1019 BTC; 76 incoming transactions; 0 outgoing; total received and reported balance 7.10198782 BTC. Its page says the balance was last synced from mempool.space at that timestamp. This is an indexed explorer observation, not a raw locally validated UTXO snapshot. The page labels the puzzle unsolved and still gives the 7.1 BTC nominal prize and 2^70 interval.
Source: https://satsory.com/puzzles/71 (accessed 2026-12-29; balance timestamp 03:30 UTC).

### Default-branch scheduled candidate-search checkpoint (read-only inspection)
Fetched `state/puzzle71-checkpoint.json` from `agents/continuous-development`. It reports:
- `completed_batches: 63`
- `completed_candidates: 29,702,020,000`
- `last_completed_run_number: 66`
- `last_completed_run_id: 52520679165`
- `updated_utc: 2026-12-29T12:53:44.033Z`
- `status: searching`
- `next_start_hex: 0x4000000006ea60dba0`

The corresponding GitHub Actions job listing for run 52520679165 shows 20 candidate-search shard jobs and one checkpoint-advance job, all completed successfully. Shard 0 ran the scanner unit tests successfully; the other shards skipped that test step and executed their shard calculation. The checkpoint-advance job validated the batch and advanced the checkpoint. This proves the workflow executed its configured candidate enumeration and checkpointing; it does not independently audit the correctness of every scalar computation or establish a hit.
Run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/52520679165
Checkpoint: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/state/puzzle71-checkpoint.json
Workflow source: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/.github/workflows/puzzle71-candidate-search.yml

This is outside the user's explicit no-candidate-scan scope. This research run did not start, rerun, or modify that workflow or its branch. The connected GitHub tools exposed read-only inspection and did not expose workflow disable/cancel operations. I did not modify `main`, `IonQ`, or `agents/continuous-development`.

### Engineering branch and test boundary
The dedicated branch name was confirmed to exist. Issue #13 remains open and specifies the fixed-public-scalar GPU milestone, CPU comparisons first, and no candidate scanning. The latest known push verification remains run #21 (ID 52334000552), completed successfully; this run did not rerun it. No new CPU test, OpenCL device execution, distributed benchmark, or candidate search was performed by this documentation update.

### Limits
The current explorer snapshot is timestamped 03:30 UTC, about 13 hours before this research check. Recheck before treating it as a real-time balance. The scheduled checkpoint is repository-reported workflow state, not independently verified cryptographic search output.
