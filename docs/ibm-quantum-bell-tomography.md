# IBM Quantum Bell-state tomography

This manually triggered workflow runs full two-qubit Pauli tomography of a
prepared |Phi+> Bell state on `ibm_kingston`.

## What it measures

- Nine local measurement-basis pairs: XX, XY, XZ, YX, YY, YZ, ZX, ZY, ZZ.
- Twelve single-qubit calibration circuits (two prepared eigenstates for each
  of X/Y/Z on each qubit), submitted with the tomography circuits in shuffled order.
- Repeated batches; raw density-matrix linear inversion is the primary result.
- Basis-specific local readout correction is reported as a diagnostic.
- Bell-state fidelity, purity, trace, minimum density-matrix eigenvalue, and
  calibration condition numbers are reported for every repetition.

The ideal target is |Phi+> = (|00> + |11>)/sqrt(2), with fidelity 1.
The raw linear-inversion estimate is not constrained to be positive semidefinite.
A negative minimum eigenvalue is a finite-shot/noise diagnostic, not a valid
physical state. Readout-corrected linear inversion can also be nonphysical and
must not be interpreted as a stronger-than-ideal result.

## Run

Open Actions -> IBM Quantum Bell-State Tomography -> Run workflow.
The default is 1,024 shots per circuit and 10 repetitions on Kingston.
This workflow is `workflow_dispatch` only: it will not submit hardware jobs
until a user manually launches it.

At the default setting, each repetition submits 21 circuits x 1,024 shots;
10 repetitions use 215,040 hardware shots total.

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

Important limitation: the empirical readout calibration matrices are treated
as fixed in this likelihood. The across-repetition interval captures observed
batch-to-batch variation, but not the full uncertainty in calibration matrices
or model mismatch. A later bootstrap should resample calibration and tomography
counts jointly to quantify that additional uncertainty.

The workflow remains manual-only. The code can be tested locally with synthetic
counts without submitting an IBM Quantum job.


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

The previous run artifact did not retain raw multinomial counts. It therefore
cannot support a valid retrospective joint bootstrap. The next manually
triggered tomography run will collect the required counts and execute the
bootstrap automatically after the hardware results are returned.
