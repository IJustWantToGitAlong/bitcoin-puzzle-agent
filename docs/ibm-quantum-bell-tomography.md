# IBM Quantum Bell-state tomography

This manually triggered workflow runs full two-qubit Pauli tomography of a
prepared |Phi+> Bell state on `ibm_kingston`.

## What it measures

- Nine local measurement-basis pairs: XX, XY, XZ, YX, YY, YZ, ZX, ZY, ZZ.
- Twelve single-qubit calibration circuits (two prepared eigenstates for each
  of X/Y/Z on each qubit), submitted with the tomography circuits in shuffled order.
- Repeated batches; raw linear inversion is retained as a diagnostic, while physical maximum-likelihood estimation (MLE) is the primary physical-state estimate.
- A joint calibration/tomography bootstrap resamples complete repetitions and multinomial calibration/measurement counts to quantify batch and readout-calibration uncertainty.
- Basis-specific local readout correction is reported as a diagnostic.
- Bell-state fidelity, purity, trace, minimum density-matrix eigenvalue, and
  calibration condition numbers are reported for every repetition.

The ideal target is |Phi+> = (|00> + |11>)/sqrt(2), with fidelity 1.
The raw linear-inversion estimate is not constrained to be positive semidefinite.
A negative minimum eigenvalue is a finite-shot/noise diagnostic, not a valid
physical state. Readout-corrected linear inversion can also be nonphysical and
must not be interpreted as a stronger-than-ideal result.

## Run

Open Actions -> IBM Quantum Bell-State Tomography -> Run workflow. The workflow is `workflow_dispatch` only and requires the `confirm_free_quota` checkbox. Its current fixed workload is 1,024 shots per circuit and 5 repetitions on Kingston: 21 circuits per repetition, 107,520 shots total, submitted as five backend jobs.

The repository reserves the full 600-second Open Plan allowance before any hardware submission and enforces one reservation per 28-day rolling window. The ledger is currently disabled until the owner verifies the IBM dashboard and records a fresh remaining-runtime value. The checkbox is a human confirmation, not an API quota check; do not launch the workflow while the ledger remains disabled or the remaining free runtime is unknown. Never use a paid fallback.

## Important interpretation limit

This is state tomography of a prepared circuit on a cloud quantum processor.
It is not a loophole-free Bell test: it does not establish spacelike separation,
event-by-event independent random setting choices, or closure of locality,
detection, and freedom-of-choice loopholes. It complements the CHSH experiment;
it does not replace those caveats.

## Physical maximum-likelihood reconstruction

The report now includes a second reconstruction in addition to the original
linear-inversion estimates. The maximum-likelihood estimator parameterizes
rho = T T-dagger / Tr(T T-dagger), so the fitted density matrix is Hermitian,
positive semidefinite, and trace one by construction. It fits all nine
four-outcome distributions using the measured basis-specific local readout
response matrices and a multinomial likelihood.

The JSON report records the MLE density matrix, Bell fidelity, purity,
minimum eigenvalue, optimizer convergence, objective value, and repetition-
level mean and 95% Student-t interval. Compare this result with raw linear
inversion; do not interpret a readout-corrected linear-inversion fidelity
above one as physical.

Important limitation: the MLE likelihood treats empirical readout calibration matrices as fixed. Its across-repetition interval captures observed batch-to-batch variation but not the full calibration uncertainty or model mismatch. The joint bootstrap below resamples calibration and tomography counts inside every replicate; it still does not remove systematic state-preparation error, model mismatch, or drift not represented by the sampled repetitions.

The workflow remains manual-only. The code can be tested locally with synthetic counts without submitting an IBM Quantum job.


## Joint calibration and tomography bootstrap

The latest workflow revision retains raw outcome counts for all nine tomography
settings and all twelve prepared-state readout calibration circuits. After a
manual hardware acquisition, `scripts/bell_tomography_bootstrap.py` performs
400 deterministic-seed bootstrap replicates by default:

1. Resample complete acquisition repetitions with replacement to represent
   batch-to-batch variation.
2. Pool the selected repetitions' counts.
3. Resample each tomography setting and each prepared-state calibration
   distribution as a multinomial sample.
4. Recompute every local readout response matrix inside that replicate.
5. Refit the physical MLE density matrix and calculate Bell fidelity, purity,
   concurrence, and negativity.

The report includes percentile 95% intervals, bootstrap convergence/failure
counts, seed, and method notes. It explicitly states that model mismatch,
within-batch drift, and systematic state-preparation error are not magically
removed by resampling.

Older artifacts that did not retain raw multinomial counts cannot support a valid retrospective joint bootstrap. The 18 November 2026 Kingston acquisition retained all 210 raw tomography/calibration count records across 10 repetitions (the then-current 10-repetition configuration), and its 400/400 bootstrap replicates converged. That acquisition reported raw fidelity 96.2598% (95% interval 95.9633–96.5562%), physical-MLE fidelity 99.3235% (99.0406–99.6063%), and joint-bootstrap fidelity 99.6053% (99.0152–99.8479%). The bootstrap interval recomputes calibration matrices within each replicate. The normalized artifact records no measured QPU runtime and unverified billing/quota usage, so it cannot establish the account's remaining Open Plan allocation. The current five-repetition workflow is a smaller future workload; its shot cap does not prove that 600 seconds remain available.
