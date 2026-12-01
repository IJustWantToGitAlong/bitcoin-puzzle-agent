# IBM Quantum hardware usage review

**Review date:** 2026-11-20 · **Scope:** completed manual runs from Nov 18 · **No new QPU jobs submitted**

## CHSH higher-power validation

Run: [44412262914](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/44412262914). Ten repetitions per backend; 1,024 shots per CHSH setting and per calibration state. Each repetition contains four CHSH settings and four calibration circuits.

| Backend | Mean raw CHSH S | 95% repetition-level t CI | Mean readout-mitigated S (exploratory) |
|---|---:|---:|---:|
| ibm_fez | 2.5176 | 2.4831–2.5521 | 2.7035 |
| ibm_marrakesh | 2.6248 | 2.5993–2.6503 | 2.8748 |
| ibm_kingston | 2.6861 | 2.6570–2.7153 | 2.8130 |

Each raw confidence interval is above the classical bound 2. The Marrakesh readout-mitigated mean exceeds the Tsirelson bound 2√2; that is an unphysical correction diagnostic, not a stronger quantum result. Readout mitigation is exploratory and raw results remain primary.

## Lower-shot replication and other tests

- CHSH backend comparison: [run 44408171581](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/44408171581), two repetitions/backend, 512 shots/setting and calibration. Raw mean S: Fez 2.5410, Kingston 2.6973, Marrakesh 2.7266. Two repetitions are too few for a stable confidence interval; treat as a consistency check.
- CHSH test: [run 44407191996](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/44407191996), 512 shots per each of four settings.
- Bell-state test: [run 44406414658](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/44406414658), 256 shots.
- Small hardware test: [run 44403589179](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/44403589179), 128 shots.
- Tomography: three acquisitions, each 10 repetitions ×21 circuits ×1,024 shots =215,040; total 645,120 shots. See [durable tomography report](ibm-quantum-bell-tomography-summary.md).

## Logged hardware workload

The completed experiments account for approximately **917,888 QPU shots** across at least **69 submitted QPU jobs**. This is a shot count, not QPU runtime; provider runtime depends on circuit execution, scheduling, and device details.

| Experiment | Shot count |
|---|---:|
| Three tomography acquisitions | 645,120 |
| CHSH higher-power, 3 backends ×10 reps | 245,760 |
| CHSH comparison, 3 backends ×2 reps | 24,576 |
| CHSH test, 4 settings ×512 | 2,048 |
| Bell-state test | 256 |
| Small hardware test | 128 |
| **Total** | **917,888** |

## Quota caution and action

IBM Open Plan currently documents 10 minutes of QPU runtime per 28-day rolling window. This account's runtime before/after these experiments is not accessible from GitHub logs, and the possible promotional allocation is not assumed active. Given the volume of jobs, the remaining free quota is **unknown and could be exhausted**.

No additional hardware run should be submitted until the IBM account dashboard confirms remaining runtime and any active credits. To prevent accidental dispatch, all QPU workflows are now manual-only and require a quota-confirmation checkbox; the tomography workflow defaults to 5 repetitions, and the higher-power CHSH workflow defaults to 5 repetitions at 512 shots. This is an acknowledgement gate, not an API-based quota check.


## Owner-verified dashboard snapshot (30 Nov 2026)

A later owner-provided dashboard snapshot recorded 10.00 RUs allocated, 5.98 used, 4.02 remaining (about 241 seconds), 69 workloads and 0 pending. This is below the repository's full 600-second reservation. The ledger records `verified_at_utc=2026-11-30T02:51:38Z`, `enabled=false`, `runtime_reservation_seconds=600`, and `verification_max_age_hours=24`. As of the 1 December review this snapshot is older than 24 hours, so it is now stale and cannot authorize a run. No quota reset, reservation reduction, paid fallback or QPU submission is permitted. A fresh owner dashboard check is required before any future run.

These CHSH runs are finite-sample, preselected measurement experiments without a loophole-free protocol. They show Bell-state correlations on hardware; they do not demonstrate quantum advantage, device-independent security, cryptanalytic capability, or progress toward Puzzle #71.


## IBM Open Plan promotion verified (20 Nov 2026)

IBM's current plan documentation confirms the standard Open Plan allocation is up to 10 minutes per 28-day rolling window. Eligible non-trial accounts that log 20 minutes of runtime within any 12-month period may opt in to a one-time 180-minute allocation for the next 12 months. The promotion is not assumed active for this account: its runtime history, eligibility, opt-in state, and remaining RUs are not visible in GitHub logs. See the [IBM plans overview](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview) and [Open Plan update](https://www.ibm.com/quantum/blog/open-plan-updates).

The current repository has **no scheduled QPU dispatch**. Hardware workflows remain manual-only pending quota verification. No additional QPU jobs were submitted during this review.


## Rolling-window budget gate correction (24 Nov 2026)

A configuration mismatch was found: the old ledger capped a run at one job and 256 shots, while the conservative tomography workflow actually submits five backend jobs and 21 circuits per repetition × 1,024 shots = 107,520 total shots. The old cap would have blocked the intended tomography workload even after an owner verified the account quota.

The guard has been corrected and tightened:

- IBM's 28-day rolling window is enforced from reservation timestamps, not a fixed calendar-month or manually invented billing-cycle boundary.
- Only the IBM Quantum Bell-State Tomography workflow on ibm_kingston is allowlisted.
- The only permitted workload is five jobs, 1,024 shots per circuit, 21 circuits per repetition, 107,520 total shots, and 400 bootstrap samples.
- The guard reserves the full 600-second Open Plan allowance before any QPU submission, allows one workflow run per 28 days, and never automatically refunds a reservation.
- The higher 2,048-shot and 10-repetition choices have been removed from the workflow.
- All IBM QPU workflows share one non-cancelling concurrency group; all other hardware workflows fail the workflow/backend allowlist.
- The production ledger remains disabled, has zero verified remaining runtime, and contains no reservations. No QPU job was submitted.

This is a conservative internal guard, not a live IBM quota API. The owner must still verify the account dashboard within 24 hours and confirm the full 600 seconds are available before enabling the ledger. If the actual remaining runtime is less than 600 seconds, the workflow remains blocked. The QPU workflow remains manual-only; there is no unattended schedule.
