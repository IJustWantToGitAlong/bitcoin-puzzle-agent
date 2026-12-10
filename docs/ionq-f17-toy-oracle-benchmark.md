# IonQ F17 toy elliptic-curve oracle benchmark

Status: offline CI passed, and two IonQ cloud simulator submissions completed successfully at 512 shots each. Both are hard-pinned to `ionq_simulator`; no physical QPU job has been run.

## Why this benchmark

IonQ Developer Relations asked for a concrete elliptic-curve circuit, including qubits, two-qubit gate count, shots, a simulator job ID, and the hardware-specific question. The repository already has a fully reversible F17 subgroup lookup oracle with exhaustive basis-state and inverse checks. This benchmark wraps that existing oracle in a small Qiskit circuit and tests one known input.

This is deliberately described as a **toy subgroup lookup-oracle test**, not a full elliptic-curve discrete-log algorithm.

## Circuit definition

Toy curve and subgroup:

- Curve: `y^2 = x^3 + x + 4 (mod 17)`
- Generator: `P = (4,2)`, order 7
- Public point: `Q = 3P = (16,6)`
- Oracle: `f(u,v) = uP + vQ = (u+3v)P`
- Test input: `u=1, v=1`; expected group coordinate is `4`, i.e. `4P`

The reversible oracle acts as:

`|u,v,z> -> |u,v,z XOR encode((u+3v) mod 7)>`

Register allocation:

| Register | Qubits |
|---|---:|
| u | 3 |
| v | 3 |
| XOR output | 3 |
| clean ancillas | 4 |
| **Total** | **13** |

Logical gate inventory for the full oracle lookup:

| Gate | Count |
|---|---:|
| X | 486 |
| CX | 0 |
| CCX / Toffoli | 729 |
| **Total logical gates** | **1,215** |

A standard six-CX decomposition of each Toffoli gives **4,374 CX-equivalent two-qubit gates** before target-specific optimization. This is a transparent decomposition estimate, not a claim about the final IonQ-native gate count. The script records the actual two-qubit operation count after transpiling against the IonQ simulator backend when the optional submission is run.

The test initializes `u=1,v=1`, leaves the output register at zero, applies the oracle, and measures the three output bits. The expected Qiskit bitstring is `100` (integer 4) on all ideal shots. Default request: 512 shots.

## Reproduction

From the repository root in PowerShell:

```powershell
py scripts/ionq_f17_oracle_benchmark.py
```

This builds the circuit, runs a local Qiskit BasicSimulator check (expected `100` on all 512 shots), and writes a resource report without submitting any cloud job. GitHub Actions repeats this check and preserves the JSON report as a workflow artifact.

Only after choosing to submit the simulator test, set \`IONQ_API_KEY\` securely in the current PowerShell session. Then run the one-command wrapper from the repository:

\`\`\`powershell
.\scripts\run_ionq_f17_simulator.ps1
\`\`\`

The wrapper prompts only if no process-level key is already set, installs the Qiskit/IonQ packages if needed, runs the benchmark with 512 shots, and clears any key it temporarily placed in the process environment when it exits. It calls the same script with the explicit submission flag; the backend name is fixed to \`ionq_simulator\`, with no QPU target or paid fallback. The report captures the actual job ID, status, counts, and backend-transpiled operation counts. Never place the API key in source code, a report, chat, or GitHub.

## What a physical QPU comparison could show

If IonQ awards credits and the user separately authorizes a hardware run, repeat this exact 13-qubit circuit at the same shot count on an explicitly named QPU. Compare the simulator's ideal `100` output with the hardware output distribution to estimate observed output-error probability for this particular circuit and execution configuration. Preserve the compiled circuit, native two-qubit operation count, raw counts, job metadata, and device calibration context.

This would characterize noise and execution behavior for a small reversible toy oracle. It would not show that the QPU discovers the discrete logarithm, executes Shor's algorithm, or has useful capability against secp256k1.

## Critical limitations

- The truth table is classically precomputed from the known relation `Q=3P`; it does not discover the discrete logarithm.
- The oracle output is a compact subgroup-coordinate encoding, not affine-coordinate point arithmetic.
- The circuit contains no superposition preparation, QFT, measurement-based period finding, or classical post-processing.
- The repository's stronger arithmetic point-addition prototype is 158 qubits and 20,599,458 X/CX/CCX gates; this 13-qubit lookup is much smaller precisely because it uses a precomputed table.
- F17 and order 7 are pedagogical and do not represent secp256k1 resource requirements.
- No Puzzle #71 prize-seeking work, candidate-key generation, address search, or private-key material is part of this benchmark.

## Current submission status

This specific circuit has two completed IonQ simulator runs, each at 512 shots with counts `100: 512`:

- First run: `01a25e6d-519d-7209-b23c-728a58096215`
- Second run: `01a260a2-ce47-7157-9835-891803007129`

Both were simulator-only (`physical: false`). The second run reproduced the first run's output and transpiled inventory: 29 qubits, 5,943 total operations, and 3,645 two-qubit operations. The saved report records the second run separately. No physical QPU job has been submitted.


## Offline CI validation — 10 December 2026

The GitHub Actions workflow completed successfully on the benchmark branch (run 6). It built the circuit, ran the Qiskit BasicSimulator check at 512 shots, verified the exact `100: 512` output and logical resource inventory, and uploaded the JSON resource report as the `f17-oracle-resource-report` artifact. This validates the circuit's ideal basis-state behavior locally in simulation. It is not an IonQ cloud submission and does not create an IonQ job ID.

Workflow run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/48479095705
\n\n## CI follow-up\n\nA fresh GitHub Actions run after the temporary-settings change completed successfully (run 15, commit `10c4d8927abe08cd85926a8eea598f49da090ed4`). It validates the offline circuit build and resource assertions only; it does not validate cloud submission or warning behavior. A second IonQ simulator run also completed with `100` on all 512 shots. The saved run metadata does not capture whether `IonQTranspileLevelWarning` appeared, so warning elimination remains unverified. The replacement API credential was used locally and must remain out of source, reports, chat, and GitHub.\n

## Second IonQ simulator execution — 10 December 2026

- Job ID: `01a260a2-ce47-7157-9835-891803007129`
- Backend: `ionq_simulator` (not physical hardware)
- Status: `JobStatus.DONE`
- Shots: 512
- Counts: `100: 512` (512/512 expected)
- Transpiled inventory: 29 qubits, 5,943 operations, 3,645 two-qubit operations

This reproduces the first simulator run. It is a repeatability check for the pedagogical F17 basis-state lookup circuit, not evidence of discrete-log solving or capability against Bitcoin Puzzle #71.
