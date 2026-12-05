# IonQ simulator validation and Research Credits preparation

Status: simulator validation complete; Research Credits application not yet submitted; no IonQ hardware credits have been awarded and no QPU jobs have been run.

## What IonQ asked for

On 4 December 2026, IonQ Developer Relations confirmed by email that independent researchers may apply to the Research Credits Program and will be considered under the same criteria as other applicants.

IonQ requested:
1. A public, accessible project repository.
2. Working IonQ simulator runs and their actual job IDs.
3. A description of the proposed circuits (qubits, gates, shots) and what physical hardware would demonstrate beyond simulation.

The repository was made public, and three simulator jobs were completed and sent to IonQ by email on 5 December 2026. A follow-up question is pending about how an unaffiliated applicant should complete the institution/profile fields in the application.

## Completed simulator experiment set

All three jobs completed successfully on the `ionq_simulator` backend at 512 shots per circuit (1,536 shots total). These are simulator results, not physical-device measurements.

| Circuit | Qubits | Main gates | Shots | Actual job ID | Returned counts |
|---|---:|---|---:|---|---|
| Bell pair | 2 | H, CNOT | 512 | `01a24384-b469-7549-9c83-26af2960b9f3` | `00: 276, 11: 236` |
| GHZ state | 3 | H, CNOT, CNOT | 512 | `01a24384-d385-762a-a272-b38ae90e12bc` | `000: 260, 111: 252` |
| Product-state control | 2 | X on qubit 0 | 512 | `01a24384-ee76-7350-b8c2-a5c29f1e9746` | `01: 512` |

The product-state count string follows Qiskit's displayed classical-bit ordering. The counts are copied from the completed simulator results and were sent to IonQ.

Interpretation:
- The Bell and GHZ circuits returned the expected correlated outcome families.
- The product-state control returned the expected deterministic outcome.
- This validates the simulator submission/results path and basic circuit construction. It does not validate physical QPU performance, demonstrate quantum advantage, recover a Bitcoin key, or solve/search Puzzle #71.

## Reproduction from Windows PowerShell

The validation script is deliberately fixed to `ionq_simulator`. It has no QPU selection or paid fallback.

Create a free IonQ Quantum Cloud account and generate an API key in its console. In PowerShell, set the key for the current terminal session (replace the placeholder locally; do not commit it):

~~~powershell
$env:IONQ_API_KEY = "YOUR_IONQ_API_KEY"
py -m pip install --upgrade qiskit qiskit-ionq
py scripts/ionq_simulator_validation.py --shots 512 --output reports/ionq_simulator_validation.json
~~~

The script writes actual job IDs and counts to the output JSON as each job completes. Keep the API key in a local environment variable or a GitHub Actions secret only. Never commit the key, paste it into an issue, or include it in reports.

## Proposed first hardware evaluation

Subject to written credit approval and confirmation of a zero-cost billing path, request a small, bounded comparison:
- Repeat the 2-qubit Bell pair, 3-qubit GHZ, and 2-qubit product-state control circuits on one named IonQ QPU, using 512 shots per circuit if IonQ considers that sufficient.
- Compare ideal simulator, noisy simulator (if available at no cost), and physical-QPU distributions.
- Preserve raw counts, circuit definitions, job IDs, device/calibration context, and execution metadata.
- Report deviations from ideal correlations and repeatability with suitable uncertainty estimates.
- Do not describe these small circuits as a test of Bitcoin key recovery or as evidence of practical cryptanalytic capability.

The hardware run is not authorized by this plan. It may occur only after written credit approval, confirmation of the covered target/quota/expiry, and a verified zero out-of-pocket billing path. Do not switch the simulator script to a QPU backend.

## Application and publication cautions

The application asks for organization/institution and profile information. The applicant has asked IonQ how an unaffiliated independent researcher should complete those fields and is waiting for guidance. Do not invent an institution, job title, or faculty profile.

Before accepting credits, review the current Research Credits terms and access agreement, including any publication-review, benchmarking-publication, or publicity provisions. Obtain clarification in writing if a provision could affect independent publication of methods and results. Do not accept terms or marketing permissions on the researcher's behalf.

## Official references

- IonQ Quantum Cloud and simulator access: https://www.ionq.com/quantum-cloud
- IonQ Research Credits Program: https://ionq.com/programs/research-credits/call-for-proposals
- IonQ Qiskit integration example: https://github.com/ionq/ionq-core
