# IonQ first hardware benchmark: F17 reversible field increment

## Purpose

A small, reproducible hardware-noise benchmark built from a real arithmetic primitive already used by the repository's toy elliptic-curve work.

The circuit implements the reversible translation

`|x=1,z,000> -> |x=1,z+1 mod 17,000>`

for valid five-bit field values. It prepares the target register in
`(|z=0> + |z=16>)/sqrt(2)`. The expected output is
`(|z=1> + |z=0>)/sqrt(2)`. The three clean work qubits must return to zero.

This is a finite-field addition primitive used in elliptic-curve arithmetic.
It is **not** a complete elliptic-curve point-addition circuit, a Shor
algorithm, secp256k1 arithmetic, or a Bitcoin Puzzle #71 search.

## Logical resources

The circuit is generated directly from the repository's exact reversible
F17 controlled-increment construction:

| Resource | Value |
|---|---:|
| Logical qubits | 13 |
| Clean ancillas | 3 |
| Toffoli (CCX) gates | 350 |
| X gates in arithmetic network | 338 |
| X gates including x=1 preparation | 339 |
| Shots | 512 |

The two-qubit native-gate count is deliberately **not estimated from a
generic Toffoli decomposition**. The runner first asks IonQ's compiler for
the native circuit and counts the published two-qubit MS/ZZ gates. If IonQ
does not publish a recognizable native artifact, the report leaves the
count blank rather than inventing one.

## What the physical run would measure

Run the same circuit on an awarded IonQ QPU and compare it with the
simulator baseline:

- probability of observing target value 0 versus 1;
- leakage into invalid field encodings 17..31;
- whether x remains 1 and all three clean ancillas remain 0;
- deviation from the ideal 50/50 target distribution;
- sensitivity to device calibration and noise, which an ideal simulator
  cannot measure.

The first comparison should use the same circuit and shot count on simulator
and hardware. A later noise-model comparison can be added separately and
labelled as a model, not as a physical result.

## Run

From the repository root on Windows PowerShell:

```powershell
python -m pip install --upgrade qiskit qiskit-ionq
$env:IONQ_API_KEY = Read-Host "Paste IonQ API key"
python experiments/ionq_f17_increment_benchmark.py
```

The script does not save or print the API key. It writes:

- `reports/ionq_f17_increment_simulator.json`
- `reports/ionq_f17_increment_compiled_native.json` (when IonQ publishes a native compile artifact)

The report contains the simulator job ID, result distribution, and the
compiler-derived two-qubit gate count when available. The ideal simulator's
512-shot counts are client-side samples from its exact probabilities; they
are not hardware shots.

## Eligibility boundary

This is proposed solely as non-commercial quantum-computing research and
evaluation of a toy finite-field arithmetic primitive. IonQ Research Credits
must not be used to pursue the Bitcoin Puzzle #71 prize. Puzzle monitoring
and any independent classical puzzle activity remain separate from this
benchmark and from the credits application.
