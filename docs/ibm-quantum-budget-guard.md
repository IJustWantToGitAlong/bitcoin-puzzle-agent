# IBM Quantum shared hardware budget guard

## Why this exists

The previous workflows each asked for a separate `confirm_free_quota` checkbox. That was not a shared control: multiple manual workflows could each be confirmed and submit hardware jobs in the same IBM billing cycle. The Qiskit Runtime connection workaround does not bypass IBM quota limits.

## Default safety state

`reports/ibm_quantum_budget.json` is intentionally committed with `enabled: false`, no billing-cycle dates, and zero verified remaining runtime. Therefore **all physical QPU submissions are blocked by default**. The connection diagnostic and offline simulations remain available because they do not submit QPU jobs.

## Enable only after checking IBM

1. Open the IBM Quantum usage page and verify the current plan, exact billing-cycle start/end timestamps, and remaining runtime.
2. Update `reports/ibm_quantum_budget.json` in a reviewed commit:
   - Set `enabled` to `true`.
   - Set `billing_cycle_start_utc` and `billing_cycle_end_utc` to the actual IBM billing-cycle boundaries, including UTC offsets.
   - Set `verified_at_utc` to the current UTC time.
   - Set `verified_remaining_runtime_seconds` to the remaining runtime shown by IBM, converted to seconds.
3. Keep the default conservative caps unless there is a deliberate, evidence-based reason to change them:
   - 600 seconds reserved per hardware workflow.
   - One QPU job per billing cycle.
   - 256 total measurement shots per billing cycle.
   - One QPU job and 256 shots maximum per workflow run.
4. Dispatch a hardware workflow only if its declared workload fits the policy and the required `confirm_free_quota` checkbox is checked.

The verification timestamp is valid for 24 hours. If it expires, submissions fail closed until the IBM dashboard is checked again.

## How reservations work

- All hardware workflows share the GitHub Actions concurrency group `ibm-qpu-monthly-budget`.
- The workflow reserves budget in the ledger and pushes that reservation to `main` before the experiment script starts.
- The experiment script independently checks for a matching reservation and refuses to initialize Qiskit without one. Workflow attempts after the first are blocked, so rerunning a failed job cannot submit duplicate hardware work.
- The ledger reserves the full configured runtime allowance. The reservation is not automatically refunded if a workflow fails or is cancelled, because the runner cannot reliably infer whether IBM accepted a job immediately before failure.
- Matrix workflows declare their total jobs and shots; large tomography/CHSH runs exceed the conservative default and are blocked before hardware submission.

## Reconcile and reset

At the end of a billing cycle, inspect IBM's usage dashboard and the ledger's reservations. Only after comparing actual IBM usage with the reservations should an owner update the ledger for the next cycle. Set the new cycle boundaries, fresh verification timestamp, actual remaining runtime, and clear or archive old-cycle reservations. Never auto-reset by calendar month: IBM billing cycles may not align with calendar months.

## Scope and limitation

The ledger is a conservative reservation gate, not a live IBM quota API. IBM's dashboard remains authoritative for billed runtime. The 256-shot cap is an additional workload guard, not a mathematical conversion from shots to runtime. The full 600-second reservation ensures that no second workflow can consume the same locally tracked allowance during the configured cycle.
