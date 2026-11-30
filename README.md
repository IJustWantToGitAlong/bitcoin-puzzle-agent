# bitcoin-puzzle-agent

Automated Bitcoin puzzle research and progress reports, plus a separate IBM Quantum experiment track.

## Bitcoin Puzzle #71

- `scripts/research.py`: monitors the public puzzle catalog.
- `scripts/classical_ecdlp_frontier.py` and `reports/classical_ecdlp_frontier.json`: reproduce the exact Lean-checked asymptotic ECDLP crossover arithmetic from the 2026 fast-ecdlp research artifact; this is not practical for 256-bit secp256k1 and does not attack HASH160.
- `scripts/github_actions_audit.py` and `reports/github_actions_audit.json`: read-only snapshot of the 12 most recent Actions runs, job/step statuses, failed jobs, and artifact metadata; it never dispatches or changes workflows.
- `scripts/puzzle71_analysis.py`: validates the published address, Base58Check checksum, HASH160, and exact 2^70 interval; writes reproducible analysis reports.
- `docs/bitcoin-puzzle-71-research.md`: explains the address-only search class, why kangaroo/BSGS are not currently applicable, and realistic quantum limits.
- `scripts/grover_query_estimator.py` and `scripts/grover_toy_simulator.py`: ideal query counts and small generic state-vector simulation (not a cryptographic oracle).
- `scripts/puzzle71_grover_oracle_component_sensitivity.py` and `reports/puzzle71_grover_oracle_component_sensitivity.json`: updated literature-based point-addition and HASH160 component sensitivities, with correctness caveats.
- `scripts/odd_signed_window_recode.py`, `tests/test_odd_signed_window_recode.py`, and `reports/odd_signed_window_recode.json`: exhaustively verify centered signed-half-table and odd-only recoding bijections/fixed-offset identities on all 65,536 16-bit windows using a toy cyclic group; no EC circuit or key search.
- The scheduled workflow runs the metadata verifier and its unit tests. It does not generate or search private keys or sign transactions.

## IBM Quantum experiments

- Every physical QPU workflow uses the shared fail-closed gate in `scripts/ibm_quantum_budget.py` and the committed ledger `reports/ibm_quantum_budget.json`. A workflow must reserve budget and push that reservation to `main` before its hardware script can initialize Qiskit.
- The ledger starts **disabled** until an owner verifies the IBM dashboard and records a fresh remaining-runtime reading. Hardware stays blocked until `enabled`, `verified_at_utc`, and `verified_remaining_runtime_seconds` are updated in a reviewed commit; verification expires after 24 hours.
- The default guard reserves the full 600-second Open Plan allowance and permits one allowlisted tomography workflow per 28-day rolling window, with 5 backend jobs and 107,520 total measurement shots (5 repetitions × 21 circuits × 1,024 shots) on `ibm_kingston`. This shot cap is a workload safeguard, not a conversion to IBM runtime. Other IBM hardware workflows are rejected by the exact workflow/backend allowlist; all six share the `ibm-qpu-28-day-window` concurrency group.
- Workflow reruns are blocked to prevent duplicate QPU submissions. Reservations are fail-closed and are not automatically refunded after failed/cancelled runs. Reconcile the ledger against IBM's dashboard before enabling a new 28-day window; do not reset by calendar month.
- See `docs/ibm-quantum-budget-guard.md` for the owner setup and reconciliation procedure.

- Hardware experiments are manual only; the tomography workflow requires an explicit free-quota confirmation and defaults to 5 repetitions at 1,024 shots. It no longer has an automatic QPU schedule.
- `scripts/ibm_quantum_bell_tomography.py`: nine-basis Bell-state tomography and physical MLE; now retains raw tomography and calibration counts.
- `scripts/bell_tomography_bootstrap.py`: resamples acquisition repetitions and multinomial outcomes, recomputes readout calibration matrices per replicate, and reports bootstrap intervals for fidelity, concurrence, and negativity.
- `schemas/quantum-experiment-result.schema.json` and `scripts/quantum_result_adapter.py`: normalize IBM raw counts, metrics, device metadata, and quota/billing status into a provider-neutral result record.
- `scripts/portable_bell_qasm.py`: generate a 21-circuit OpenQASM 2.0 Bell-tomography/calibration suite that is provider-neutral and does not dispatch jobs.
- `scripts/openquantum_result_adapter.py`: validate downloaded Open Quantum count records and normalize them to the same schema; preserves raw provider strings and emits `counts_logical` in ascending logical-qubit order with classical-bit mapping/order metadata. No tomography metrics until a common analysis step is run.
- `docs/open-quantum-portable-experiment.md`: experiment bundle, safe account setup, and normalization instructions.
- The tomography workflow runs the bootstrap and schema validation after a manually confirmed hardware acquisition. Existing older artifacts without raw counts cannot be retrospectively bootstrapped.

## Research reports and provider access

- `reports/ibm-quantum-hardware-usage-review.md`: CHSH backend comparison, logged QPU shots, and free-quota caution.
- `reports/ibm-quantum-bell-tomography-summary.md`: three physical tomography acquisitions and joint-bootstrap results.
- `docs/quantum-provider-access.md`: current no-cost and sponsored QPU access matrix, including Open Quantum's $50 Spark credits (Public Compute only, 90-day expiry) and explicit quote/credit safeguards.
- `docs/quantum-result-schema.md`: provider-neutral experiment record and adapter.
- `reports/puzzle71_gpu_feasibility.json`: optimistic third-party GPU throughput scenarios (not project benchmarks).
- `reports/puzzle71_benchmark.json`: fixed public-vector CPU throughput benchmark, with exact uniform random-order expectation `(N+1)/2`; not a candidate search.

## Safety and interpretation

The quantum experiments characterize small-device quantum correlations; they do not solve the Bitcoin puzzle. The Bitcoin research workflow validates public challenge metadata only. No private keys are stored, and no transactions are constructed or signed.
## BOINC Central research prototype

- `docs/buda-orbit-research.md`: proposed open computational-mathematics workload for validating six-unit orbit histograms over finite rings; eligibility is not guaranteed and no jobs should be submitted before BOINC Central approval.
- `scripts/buda_orbit_job.py`, `scripts/make_buda_orbit_batch.py`, and `scripts/aggregate_buda_orbit_jobs.py`: deterministic BUDA task worker, batch ZIP generator, and strict coverage/result aggregator.
- `containers/buda-orbit/Dockerfile`: BUDA variant definition; configure the worker as an app file and task/result as input/output files. `Dockerfile.local` is only for local Podman smoke tests.
- `tests/test_buda_orbit_jobs.py` and `.github/workflows/buda-orbit-tests.yml`: automated correctness and container-build checks.

- `Run-BUDA-Local-Test.cmd` (or `scripts/run_buda_local.ps1`): one-click Windows local test runner; builds with Podman, runs the full width-10 test by default, validates the expected histogram, and saves timestamped artifacts/logs. It never submits BOINC jobs.
- `Run-BUDA-Scale-Tests.cmd` (or `scripts/run_buda_scale_tests.ps1`): one-click sequential width-11 and width-12 local scale tests; each run uses the validated Podman worker and records a JSON summary plus logs. Pass custom widths as arguments if needed, for example `Run-BUDA-Scale-Tests.cmd -Widths 10 11`. It does not submit volunteer jobs.
- `Run-BUDA-Partitioned-Test.cmd` (or `scripts/run_buda_partitioned_test.ps1`): one-click local simulation of independently partitioned worker jobs (default width 12, 1,048,576 residue pairs per job), followed by strict result aggregation. It verifies exact interval coverage, task hashes, safety flags, per-job counts, and the combined closed-form histogram. It never submits BOINC work.

- `docs/BOINC-CENTRAL-APPLICATION-DRAFT.md`: candid draft application, preliminary inquiry, local validation evidence, and submission checklist. It records that the current repository is private and has no owner-approved open-source license; public release and license selection remain owner decisions. No application or volunteer jobs have been submitted.

- `docs/BOINC-CENTRAL-FIT-ASSESSMENT.md`: candid no-go assessment explaining why the known orbit-histogram repeat test is not yet a defensible volunteer-science project, plus a path to independent mathematical review. The application draft is on hold; no jobs are submitted.

- `docs/FINITE-RING-ORBIT-COUNT-ANALYSIS.md`: derives the exact total orbit count for every modulus using Burnside's lemma; explains why scaling the existing fixed-answer enumeration does not establish a volunteer-computing research need.

- `scripts/buda_orbit_burnside.py`: exact Burnside fixed-point formula for the total orbit count at any positive modulus; tested against direct orbit enumeration for small moduli. This is an analytic cross-check, not a new scientific result.

- `docs/GENERAL-MODULUS-ORBIT-CLASSIFICATION.md`: derives the complete orbit-size distribution (sizes 1, 2, 3, and 6) for every positive modulus and documents the brute-force cross-checks.

- `docs/BOINC-CENTRAL-RESEARCH-FIT-BENCHMARK.md`: compares the orbit prototype with current BOINC Central math workloads, including the published dimension-subgroups project, and records a collaboration-first route without claiming another researcher's work.

## Project Steward Agent

- `scripts/project_steward.py` and `.github/workflows/project-steward.yml`: free deterministic project steward that runs weekly and on relevant changes, validates the BOINC prototype, publishes a report artifact, and maintains one persistent next-steps issue. It does not use a paid AI API, edit code, publish the repository, contact researchers, or submit volunteer jobs. See `docs/PROJECT-STEWARD-AGENT.md`.

## Research Discovery Radar

- `scripts/research_radar.py` and `.github/workflows/research-radar.yml`: free weekly Crossref metadata search for computational group theory, finite-ring actions, orbit counting, and computational algebra. It refreshes one research-leads issue and uploads a report. It is a literature-discovery aid only, not a systematic review or novelty detector; every candidate requires full-text and independent expert review. See `docs/RESEARCH-DISCOVERY-RADAR.md`.

- `docs/FINITE-GROUP-RESEARCH-TRIAGE.md`: sourced initial review of three possible computational-group-theory directions, including the important correction that the 2025 survey's order-1024 problem statement needs reconciliation with later classification work. The p^8 direction is a review candidate only, not yet approved as a project.
