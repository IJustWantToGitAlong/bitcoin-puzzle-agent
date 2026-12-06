# CI failure triage and external distributed-search option — 2026-12-05

## Scope

This is a read-only triage of GitHub Actions failures received on 2026-12-05 and a review of the newly public The Puzzle BOINC project. No workflow was rerun, no code was changed, no account was created, and no search client or task was started.

## 1. GitHub Actions failure triage

Gmail notifications identified these failed runs on `main`:

- Quantum Offline Tests: run `47547529871`, job `145759430721`.
- Quantum Offline Tests retry: run `47547550545`, job `145759494329`.
- Bitcoin Puzzle Research: run `47547529839`, job `145759431068`.

The corresponding job logs show that the workflows progressed through their earlier validation and research steps. In both workflows, the failing step was the integrated toy Eisenstein point-accumulator test.

The failure is localized to:
- `scripts/toy_eisenstein_point_accumulator.py`
- `tests/test_toy_eisenstein_point_accumulator.py`

The reported failing checks are:
- `deferred_phase_oracle_matches_truth_table`
- `deferred_phase_removed`
- `all_final_phases_global`

The diagnostic snapshots show that the measured phase masks align with the independently calculated deferred-phase mask through:
- measured-carry selection;
- X-basis measurement of the residual (D_b);
- group arithmetic;
- X-basis measurement of (D_x);
- the state immediately before the combined phase oracle.

The mismatch is reported after the combined phase-oracle operation for the `seeded_common_outcomes` branches. Forced-zero and forced-one cases are not listed as failures. This narrows the defect to the interaction between the seeded measurement outcomes and the integrated phase-oracle correction, but does not yet identify the exact faulty gate or descriptor mapping.

The ordinary tests and earlier workflow steps passed, including the fail-closed IBM budget gate, public puzzle metadata checks, classical benchmark arithmetic, Grover estimators, and earlier toy-circuit components. This is not evidence of a Puzzle #71 key-search failure: the failing experiment is a small-field educational circuit and is not used to search the puzzle.

**Decision:** do not weaken assertions, mark the test as expected-failure, or rerun the workflow just to clear the red status. Preserve the failure and isolate the phase-oracle mapping in a local deterministic reproduction before changing code. No code fix is claimed in this report.

## 2. The Puzzle BOINC project — newly available public option

The official project site now advertises a public volunteer-computing project at https://thepuzzle.cloud/.

The site's current description says:
- it distributes the (2^{70})-candidate interval in (2^{34})-key work blocks through BOINC;
- results are returned encrypted and verified before credit is granted;
- its current applications support 64-bit Windows and Linux;
- the site now lists GPU applications for NVIDIA, AMD Radeon, and Intel graphics;
- the project reports its own volunteer search progress separately from externally completed results.

At the time of this review, the site's displayed progress was:
- 0.021% checked by this project's volunteers;
- 0.00046% checked by volunteers in the preceding 24 hours;
- 0.0016% externally completed and excluded from its search;
- 0.023% total checked.

These figures are a dated website snapshot, not independently audited throughput or a guarantee that the project will find the key first.

### Prize and control terms

The official About page states that if the project finds the key:
- 20% is set aside for taxes;
- 40% goes to the project operator;
- 40% is shared among volunteers in proportion to valid returned work credit.

The rules also state that only work returned to this BOINC project before a key result counts toward the volunteer share. Work performed outside the project is not included in that share. If someone solves the puzzle outside the project, the project rules say there is no volunteer pool payout. The rules include payout thresholds, a 30-day claim window, and Lithuanian governing law.

The project is therefore **not equivalent to a solo pool or an arrangement that gives the user the full 7.1 BTC**. Participation would mean accepting a shared-reward structure and project-specific rules. The site describes a CPU client and GPU applications, including Intel graphics; that is a separate client/backend from the previously tested btcpuzzle 2.0.1 executable. The previous Intel Iris Xe self-test failure does not establish whether this separate project's Intel GPU application is correct or suitable.



### Intel Iris Xe-specific follow-up

The official About page explicitly lists Intel Iris Xe as supported on Windows and Linux (alongside UHD 730+ and Arc), while excluding older HD Graphics/UHD 600–630 devices as too slow. The Applications page lists a Windows `opencl_intel_gpu` application, version 1.21, created 12 Nov 2026, with a displayed average of 342 GFLOPS; its Linux counterpart displays 384 GFLOPS. These are project-reported application averages, not a benchmark of this user's particular Iris Xe device. This is a materially different implementation from the previously tested btcpuzzle 2.0.1 OpenCL backend, which failed correctness self-tests. It is still not a reason to assume correctness or begin work without approval.

The About page also states that the search application is proprietary/not open source. The live server-status page reported the scheduler, download/upload servers, and key-range validator running; 1,992 tasks ready to send, 2,353 in progress, 174 users with credit, and 818 computers with credit. The main page showed 0.00046% of the range checked by project volunteers in the preceding 24 hours. If that one-day rate were held constant, it would correspond to roughly 595 years for a full range pass; this is only an illustrative extrapolation from a volatile 24-hour snapshot, not a forecast or claim about all external searchers.

### Decision

This is a potentially useful no-rental-cost way to contribute local compute, but it does not improve the historical-wallet research hypothesis and it does not guarantee a meaningful payout. No account, team, client installation, BOINC attachment, GPU execution, or work-unit request was initiated. The user's existing constraints remain in force: no scans or client execution without explicit approval, and no paid cloud or hardware.

## 3. Email status checked

- IonQ's December 4 reply confirms that unaffiliated independent researchers may apply under the same criteria as other applicants. It requested a working public repository, simulator job IDs, circuit specifications, and a justification for hardware execution. The user's December 5 follow-up asked for clarification of institutional form fields, eligibility for this project, ownership/publication terms, and completely no-cost access. No reply to that latest follow-up was present at the time of this review.
- Berkeley AQT's thread contains the original inquiry and the December 5 contact-details follow-up; no AQT response was present.
- An IonQ account-notification email dated December 4 reports that an API key named `BitcoinPuzzleCracking` was added. The email does not reveal the key value. If the account owner did not create that key, it should be revoked in the IonQ account settings; API keys must not be pasted into chat or committed to GitHub.

## 4. Next steps

1. Reproduce the seeded-outcome phase-oracle mismatch locally with the exact failing seeds and preserve a minimal counterexample.
2. Inspect the phase-function descriptor mapping and the measurement-record dot products; do not alter the expected truth table to force a pass.
3. Re-run the full offline test suite only after a concrete fix has independent checks.
4. Keep the BOINC option separate from the research branch. Ask the user before any registration, installation, or search execution.
5. Continue the pre-2015 wallet/source investigation only where a result can narrow the unknown creator transform or produce a fixed, independently validated match against solved puzzle examples.

## References

- The Puzzle project overview and progress: https://thepuzzle.cloud/
- The Puzzle official prize and task rules: https://thepuzzle.cloud/about.php
- The Puzzle news entry announcing public availability: https://thepuzzle.cloud/old_news.php
- GitHub Actions run 47547529871: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47547529871
- GitHub Actions run 47547529839: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47547529839
