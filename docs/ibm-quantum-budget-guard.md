# IBM Quantum shared hardware budget guard

## Why this exists

The free IBM Open Plan allowance is account-level and uses a 28-day rolling window. Separate workflow checkboxes are not a shared quota control, so all physical IBM workflows use one committed, fail-closed ledger and a common GitHub Actions concurrency group.

## Default safety state

`reports/ibm_quantum_budget.json` is committed with `enabled: false` and no reservations. The latest owner-provided IBM dashboard screenshot (verified 2026-11-30 02:51:38 UTC) showed 4.02 RUs remaining. IBM defines 1 RU as 1 minute of standard QPU compute, so this is approximately 241 seconds—less than the guard's fixed 600-second reservation. The verified balance is recorded, but **all physical QPU submissions remain blocked**. Offline tests and simulations remain available.

The ledger is not a live IBM quota API. The IBM dashboard is authoritative. A workflow checkbox is only an owner acknowledgement; it does not query or verify account quota.

## Enable only after checking IBM

1. Open the IBM Quantum usage dashboard and verify that the account is on the free Open Plan, inspect its current 28-day rolling-window usage, and confirm the actual remaining runtime. Do not enable the ledger if the plan, remaining allowance, or prior usage is uncertain.
2. Update `reports/ibm_quantum_budget.json` in a reviewed commit:
   - Set `enabled` to `true`.
   - Set `verified_at_utc` to the current UTC timestamp with an explicit UTC offset.
   - Set `verified_remaining_runtime_seconds` to the remaining runtime shown by IBM, converted to an integer number of seconds (0–600).
   - Keep all fixed caps and allowlist values unchanged.
3. The guard enforces these fixed limits:
   - 600 seconds reserved for the one permitted workflow run.
   - At most one allowlisted workflow run per 28-day rolling window.
   - Exactly 5 backend jobs for the authorized tomography run.
   - At most 107,520 total measurement shots for that run (5 repetitions × 21 circuits × 1,024 shots).
   - Only workflow `IBM Quantum Bell-State Tomography` on backend `ibm_kingston`.
4. Open Actions → IBM Quantum Bell-State Tomography → Run workflow and check `confirm_free_quota` only after the dashboard verification. The workflow runs offline preflight tests first, then reserves the budget and commits that reservation to `main` before the hardware script can initialize Qiskit.

The verification timestamp is valid for 24 hours. If it expires, submissions fail closed until the IBM dashboard is checked again. The full 600 seconds must be available because the guard reserves the entire Open Plan allowance rather than estimating runtime from shots. The dashboard currently shows only 4.02 RUs (about 241 seconds), so do not enable the ledger or dispatch hardware jobs until a fresh dashboard check confirms at least 600 seconds are available.

## How reservations work

- All six IBM hardware workflows share the GitHub Actions concurrency group `ibm-qpu-28-day-window`.
- Only the exact tomography workflow/backend pair is allowlisted. The other Bell/CHSH/hardware workflows fail the shared guard before any hardware script can initialize Qiskit.
- The workflow reserves the full 600-second runtime allowance and the fixed job/shot workload in the ledger, then pushes that reservation to `main` before hardware submission.
- The experiment script independently calls `require_reservation()` and refuses to initialize Qiskit unless the matching committed reservation exists for the same workflow run and backend.
- Workflow reruns after the first attempt are blocked. Reservations are not automatically refunded after failed or cancelled runs because the runner cannot reliably infer whether IBM accepted a job immediately before a failure.
- The 107,520-shot ceiling is a workload guard, not a mathematical conversion from shots to IBM runtime. Actual billed runtime must be reconciled against IBM's dashboard.

## Reconcile the rolling window

After a reservation ages out of the 28-day window, the ledger remains disabled until an owner performs a fresh dashboard check. Compare actual IBM usage with the reservation, then update the verified timestamp and remaining-runtime value in a reviewed commit. Do not reset by calendar month or assume an expired local reservation means IBM quota has replenished.

## Scope and limitation

The ledger is a conservative local reservation gate, not a live IBM quota API or a billing guarantee. It does not change account credentials, plan settings, billing, or secrets. If IBM's dashboard shows less than 600 seconds remaining, the guard blocks the run—even if the owner believes the actual experiment might fit. Do not lower the reservation or increase the workload to bypass that protection.
