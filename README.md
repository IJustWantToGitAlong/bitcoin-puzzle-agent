# bitcoin-puzzle-agent

Automated Bitcoin puzzle research and progress reports, plus a separate IBM Quantum experiment track.

## Bitcoin Puzzle #71

- `scripts/research.py`: monitors the public puzzle catalog.
- `scripts/puzzle71_analysis.py`: validates the published address, Base58Check checksum, HASH160, and exact 2^70 interval; writes reproducible analysis reports.
- `docs/bitcoin-puzzle-71-research.md`: explains the address-only search class, why kangaroo/BSGS are not currently applicable, and realistic quantum limits.
- The scheduled workflow runs the metadata verifier and its unit tests. It does not generate or search private keys or sign transactions.

## IBM Quantum experiments

- Hardware experiments are manual only; the tomography workflow requires an explicit free-quota confirmation and defaults to 5 repetitions at 1,024 shots. It no longer has an automatic QPU schedule.
- `scripts/ibm_quantum_bell_tomography.py`: nine-basis Bell-state tomography and physical MLE; now retains raw tomography and calibration counts.
- `scripts/bell_tomography_bootstrap.py`: resamples acquisition repetitions and multinomial outcomes, recomputes readout calibration matrices per replicate, and reports bootstrap intervals for fidelity, concurrence, and negativity.
- `schemas/quantum-experiment-result.schema.json` and `scripts/quantum_result_adapter.py`: normalize raw counts, metrics, device metadata, and quota/billing status into a provider-neutral result record.
- The tomography workflow runs the bootstrap and schema validation after a manually confirmed hardware acquisition. Existing older artifacts without raw counts cannot be retrospectively bootstrapped.

## Safety and interpretation

The quantum experiments characterize small-device quantum correlations; they do not solve the Bitcoin puzzle. The Bitcoin research workflow validates public challenge metadata only. No private keys are stored, and no transactions are constructed or signed.
