# Portable quantum experiment results

The project uses a provider-neutral JSON record so scientifically comparable
experiment families can be translated across IBM, IonQ, Rigetti, Quantinuum,
Google, AQT, and other gate-model targets. Annealing/analog results use the
same outer schema but should record samples/energies rather than gate circuits.

Schema: `schemas/quantum-experiment-result.schema.json` (JSON Schema 2020-12).

The record explicitly distinguishes:
- **Physical device vs simulator:** `device.is_physical` and `execution.execution_type`.
- **Actual resource usage vs unknown:** QPU runtime and quota fields may be null; wall-clock workflow duration is not QPU usage.
- **Billing vs quota:** a zero-dollar plan can still have finite runtime or storage costs. Verification flags are not inferred.
- **Raw evidence vs summaries:** raw counts/samples and estimator outputs are separate; metrics identify their estimator and uncertainty method.
- **Reproducibility:** provider/device, job IDs, experiment family, shots, repetitions, SDK/compiler, optimization, and circuit hashes are recorded when known. Unknown fields remain null/empty.

The IBM adapter normalizes nine-basis Bell-state tomography artifacts:

```bash
python scripts/quantum_result_adapter.py \
  --input bell_tomography_ibm_kingston.json \
  --bootstrap bell_tomography_bootstrap.json \
  --output quantum_experiment_result.json \
  --source-commit "$GITHUB_SHA"
```

It preserves each repetition's tomography and calibration counts and includes
raw, readout-corrected, physical-MLE, and joint-bootstrap metrics. Synthetic
adapter/schema tests run before hardware acquisition.

The portable Open Quantum circuit bundle and result normalizer are documented
in `docs/open-quantum-portable-experiment.md`. Generate the 21 QASM circuits
with `scripts/portable_bell_qasm.py`, then normalize a downloaded counts file:

```bash
python scripts/openquantum_result_adapter.py \\
  --input openquantum_counts.json \\
  --manifest reports/portable_bell_qasm/manifest.json \\
  --output openquantum_result.json \\
  --device "YOUR_LIVE_BACKEND_ID" --technology trapped-ion --shots 512 \\
  --execution-type hardware --physical \\
  --execution-plan public --queue-priority standard
```

Replace `YOUR_LIVE_BACKEND_ID` with a device code from live backend discovery. This adapter validates the full circuit set, bitstring widths, and shot totals.
It does not calculate tomography metrics or infer billing/quota; credit usage
must be supplied and explicitly verified. No hardware dispatch is implemented.

**Portability is not pooling:** comparable experiments can be run independently
on different devices and statistically compared; qubits from separate providers
are not combined into one processor. Annealing targets require valid Ising/QUBO
formulations and classical baselines; they do not implement gate-model Shor.
