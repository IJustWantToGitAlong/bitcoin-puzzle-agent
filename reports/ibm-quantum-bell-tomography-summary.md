# IBM Quantum Bell-state tomography: durable summary

**Device:** ibm_kingston · **Experiment:** 2-qubit Bell-state tomography · **Hardware:** physical QPU · **Review date:** 2026-11-19

Three successful hardware acquisitions are now documented. All three used 1,024 shots per circuit, 21 tomography/calibration circuits per repetition, and 10 repetitions each (215,040 shots per acquisition; 645,120 shots total across the three acquisitions). This is a record of actual completed runs, not a planned workload.

## Run comparison

| Acquisition | GitHub Actions run | Repetitions | Mean raw fidelity | 95% t CI (raw) | Mean physical MLE fidelity | 95% t CI (MLE) |
|---|---|---:|---:|---:|---:|---:|
| 1 | [44414675753](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/44414675753) | 10 | 96.3379% | 96.0272–96.6486% | Not in artifact | — |
| 2 | [44416838138](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/44416838138) | 10 | 96.1426% | 95.8170–96.4682% | 99.3356% | 99.1185–99.5527% |
| 3 | [44421957122](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/44421957122) | 10 | 96.2598% | 95.9633–96.5562% | 99.3235% | 99.0406–99.6063% |

The repetition-level descriptive aggregate is:

- Raw reconstruction: **96.2467%**, 95% t interval **96.0871–96.4064%** (30 repetitions across 3 acquisitions).
- Physical MLE: **99.3295%**, 95% t interval **99.1689–99.4901%** (20 repetitions from acquisitions 2 and 3; acquisition 1 predates MLE retention).

These aggregate t intervals treat repetition batches as independent. They are descriptive and do not model shared calibration/systematic effects across an acquisition; the raw-count joint bootstrap is only available for acquisition 3.

## Acquisition 3: joint calibration/tomography bootstrap

Artifact: [GitHub artifact 14482776723](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/44421957122)

The artifact retains raw tomography and calibration counts for all ten repetitions. A hierarchical bootstrap resampled whole repetitions and then multinomial tomography and calibration outcomes, recomputed each calibration matrix, and refit a physical MLE. **400/400 replicates converged; 0 failed.**

| Metric | Pooled point estimate | 95% percentile interval |
|---|---:|---:|
| Bell Φ+ fidelity | 99.6053% | 99.0152–99.8479% |
| Purity | 99.4032% | 98.2922–99.8823% |
| Concurrence | 0.9940 | 0.9842–0.9987 |
| Negativity | 0.4969 | 0.4911–0.4992 |
| Minimum density-matrix eigenvalue | 1.8090×10⁻⁷ | 5.2014×10⁻¹⁰–8.3298×10⁻⁶ |

The pooled-count bootstrap point estimate differs from the mean of per-repetition MLEs because it pools counts and jointly re-estimates calibration. It should not be treated as interchangeable with the repetition-level t interval.

Readout-corrected linear inversion is diagnostic only: it can produce nonphysical density matrices and fidelity values greater than 1. Use the physical MLE and joint bootstrap for the primary state estimate.

## Interpretation and limits

- The experiment supports a high-fidelity two-qubit Bell-state preparation/measurement result on ibm_kingston under this measurement model.
- It does not demonstrate a cryptographic algorithm, Shor, Grover, a quantum advantage, or progress toward solving Bitcoin Puzzle #71.
- The artifact does not contain QPU runtime seconds or account usage before/after the run. The account's remaining IBM Open Plan quota is **not verified** here. No additional hardware job is authorized by this report.

A separate owner-verified dashboard snapshot on 30 November 2026 later recorded 4.02 RUs (about 241 seconds) remaining, below the repository's 600-second reservation. That snapshot is now older than the 24-hour freshness gate, and the local budget policy remains disabled. It does not retroactively reveal the runtime consumed by this historical acquisition and does not authorize another QPU job; see [the hardware usage review](ibm-quantum-hardware-usage-review.md) and [the budget ledger](ibm_quantum_budget.json).
- Older artifacts do not contain the raw counts/calibration data needed for the joint bootstrap; they cannot be retroactively analyzed with the same method.

The provider-neutral result schema and IBM adapter are now implemented and tested on the actual third-acquisition artifact. The next milestone is a second gate-model provider adapter, only after free physical-QPU access and quota/billing are verified, to compare the same Bell experiment across architectures.
