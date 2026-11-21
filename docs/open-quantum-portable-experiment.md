# Portable Bell-state tomography circuits

This bundle is a small, provider-neutral OpenQASM 2.0 experiment for later physical-QPU comparisons. It does not submit jobs.

## Circuit family

The generator `scripts/portable_bell_qasm.py` produces 21 deterministic circuits:

- **9 tomography circuits:** prepare `|Φ+⟩ = (|00⟩+|11⟩)/√2 and measure the two qubits in all combinations of X, Y, and Z.
- **12 basis-specific calibration circuits:** for each qubit, each basis X/Y/Z, and each eigenstate bit 0/1, prepare the corresponding Pauli eigenstate, apply the measurement-basis rotation, and measure that qubit.

Measurement rotations:
- X: H
- Y: S† then H
- Z: no rotation

The emitted manifest maps each circuit to a stable ID, role, basis, qubit/prepared bit where applicable, QASM filename, and classical-bit mapping. Calibration circuits use a single classical bit; tomography circuits measure both qubits. X calibration prepares |+⟩/|−⟩, Y prepares |+i⟩/|−i⟩, and Z prepares |0⟩/|1⟩ so the basis rotation maps each known eigenstate to its expected classical bit.

## Generate

```bash
python scripts/portable_bell_qasm.py --output-dir portable_bell_qasm
```

The output is `manifest.json` and 21 files under `qasm/`. The generator and tests require only the Python standard library.

## Cross-provider experiment plan

Once an account and a free physical-QPU balance are verified, run this exact circuit family on one small gate-model target at a time. A conservative first acquisition is 256–512 shots/circuit (5,376–10,752 shots total), followed by a second provider only if its independent credit/billing limit is verified. Compare raw counts and uncertainty with the same analysis pipeline; record device calibration, SDK/transpiler versions, physical target, credit usage, task IDs, and timestamps.

Open Quantum currently advertises $50 of Spark credits claimable every 90 days without a credit card, valid on Public Compute only; Spark expires after 90 days. It supports IonQ, Rigetti, IQM, and AQT through a unified SDK. The job-preparation quote is the exact cost before submission. Set Public Compute + Standard priority and `auto_approve_quote=False`, and stop if the quote exceeds the remaining Spark balance. The account must not have purchased Full credits that could be consumed as fallback. No credentials are included in this repository and no job is submitted by this circuit generator.

## Limitations

- QASM is not transpiled to any device's native gate set.
- Provider-specific measurement order/bit-string convention must be checked and normalized.
- Basis rotations and calibration circuits need hardware-aware validation; this bundle is not a substitute for provider job metadata or an error model.
- This is a Bell-state characterization experiment, not a cryptanalytic computation or quantum-advantage demonstration.
