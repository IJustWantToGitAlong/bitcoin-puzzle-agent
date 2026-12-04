# IonQ simulator validation and Research Credits preparation

Status: preparation only. No IonQ jobs have been submitted by this repository, no job IDs are claimed, and no hardware credits have been awarded.

## What IonQ asked for

On 4 December 2026, IonQ Developer Relations confirmed by email that independent researchers may apply to the Research Credits Program. Before applying, IonQ asked for:

1. A public, accessible project repository.
2. Working IonQ simulator runs and their job IDs.
3. A description of the circuits (qubits, gates, shots) and what physical hardware would add beyond simulation.

The project owner replied that the repository was public and would run simulator tests. This document tracks that work.

## Safety and billing boundary

- Use the direct IonQ Quantum Cloud account at https://cloud.ionq.com/.
- IonQ advertises free access to its ideal and noisy simulators. Simulator jobs are distinct from QPU hardware jobs.
- The companion script below hard-codes the backend name ionq_simulator; it has no hardware backend selection or fallback.
- Never change the backend to a QPU, use a hardware target, or approve a paid quote as part of this simulator-validation stage.
- Keep IONQ_API_KEY in a local environment variable or a GitHub Actions secret only. Never commit the key, paste it into an issue, or include it in reports.
- Verify the account console identifies the selected target as a simulator before submitting. If the SDK/account presents a charge, credit requirement, or hardware choice, stop.
- Job IDs and result files must be copied from actual completed jobs. Do not fabricate IDs or infer successful completion from a submission response.

## Initial simulator experiment set

Run three small circuits at 512 shots each. They validate the SDK connection, entanglement preparation, and measurement pipeline; they do not attack Bitcoin Puzzle #71 or demonstrate a cryptographic speedup.

| Circuit | Qubits | Main gates | Shots | Purpose |
|---|---:|---|---:|---|
| Bell pair | 2 | H, CNOT | 512 | Two-qubit correlation baseline |
| GHZ state | 3 | H, CNOT, CNOT | 512 | Multi-qubit entanglement and measurement |
| Product-state control | 2 | X on qubit 0 | 512 | Measurement/readout control |

Total planned simulator shots: 1,536. Record the actual SDK/compiler versions, job IDs, returned counts, timestamps, and backend label.

## Run from Windows PowerShell

Create a free IonQ Quantum Cloud account and generate an API key in its console. In PowerShell, set the key for the current terminal session (replace the placeholder locally; do not commit it):

~~~powershell
$env:IONQ_API_KEY = "YOUR_IONQ_API_KEY"
py -m pip install --upgrade qiskit qiskit-ionq
py scripts/ionq_simulator_validation.py --shots 512 --output reports/ionq_simulator_validation.json
~~~

The script uses only the IonQ simulator backend. It writes actual job IDs and counts to the output JSON after each job completes. Review the console target and the script before running. If the package API has changed, stop and update the script against the current official SDK documentation rather than switching targets.

## What to send IonQ after simulator validation

Submit the three real job IDs and the generated JSON report with the Research Credits application. A modest initial hardware request should be justified as a comparison against the simulator, not as an attempt to solve the 256-bit puzzle.

A possible hardware study, subject to IonQ's advice and an approved credit allocation:

- Repeat the Bell and GHZ circuits on one named IonQ QPU, using the same shot count and circuit definitions.
- Compare ideal simulator, noisy simulator, and physical QPU distributions.
- Report raw counts, confidence intervals, calibration context, job IDs, and any mitigation settings.
- Quantify how hardware noise changes the observed correlations and how repeatable the results are.
- Do not claim that these small circuits solve, or materially advance solving, Bitcoin Puzzle #71.

The hardware run is not authorized by this plan. It may occur only after written credit approval, confirmation of the covered target/quota/expiry, and a verified zero out-of-pocket billing path.

## Official references

- IonQ Quantum Cloud and simulator access: https://www.ionq.com/quantum-cloud
- IonQ Research Credits Program: https://ionq.com/programs/research-credits/call-for-proposals
- IonQ Qiskit integration example: https://github.com/ionq/ionq-core
