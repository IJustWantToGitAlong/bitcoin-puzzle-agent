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


## Current official application and contract review — 5 December 2026

The live IonQ application page currently states that eligibility is limited to verifiable researchers/teachers from a government research or accredited academic institution. It requires an organization name and a link to the applicant's profile at that institution; a faculty directory page or similar is preferred. This does not resolve the applicant's unaffiliated status, despite the 4 December email saying independent researchers may apply under the same criteria. The applicant's clarification email remains unanswered. Do not invent an institutional affiliation or submit an application until IonQ explains the correct route.

The current Research Credits Terms and Conditions state that credits are valid only for educational and non-commercial uses. They also state that use for commercial purposes can void the credit and make the user liable for credits used. Because this research aims at a public Bitcoin puzzle prize, whether IonQ considers that use non-commercial needs written clarification before applying or using credits.

The current Access Agreement says the customer retains ownership of Customer Data, while granting IonQ a non-exclusive, worldwide, royalty-free, fully paid license to use that data in providing the services. It also restricts disclosure of benchmark/evaluation results without prior written consent and requires prior written consent before publishing results of compute services. The application separately requires agreement to a permission allowing IonQ and its cloud partners to use project details in marketing materials. These terms do not expressly settle ownership of any independently won puzzle prize; do not infer that they do. Ask IonQ to confirm in writing that the user's independent methods, code, findings, and any prize remain the user's, and whether public release of relevant results is permitted.

No application has been submitted, no terms have been accepted, no credits have been awarded, and no hardware job has been authorized. Do not create a paid job, use a cloud partner, or rely on a credit balance as a substitute for an explicit no-charge billing path.

Current official pages:
- Application: https://ionq.com/programs/research-credits/application
- Call for Proposals: https://www.ionq.com/programs/research-credits/call-for-proposals
- Terms and Conditions: https://www.ionq.com/programs/research-credits/terms-and-conditions
- Access Agreement: https://www.ionq.com/programs/research-credits/access-agreement


## Additional simulator validation run — 9 December 2026 (local time)

A second three-circuit validation run was completed from Windows using Python 3.15.2, Qiskit 2.6.3, and qiskit-ionq 1.1.1. The job timestamps are recorded in UTC (2026-12-10 05:00:36 through 05:00:57), corresponding to the evening of 9 December 2026 in Pacific time. The backend was `ionq_simulator`; the report records `physical: false`.

| Circuit | Qubits | Main gates | Shots | Actual job ID | Returned counts | Status |
|---|---:|---|---:|---|---|---|
| Bell pair | 2 | H, CNOT | 512 | `01a25e53-2740-742c-a394-b00eaac1ae34` | `00: 254, 11: 258` | DONE |
| GHZ state | 3 | H, CNOT, CNOT | 512 | `01a25e53-42a2-7053-9b78-070d92f37a4c` | `000: 253, 111: 259` | DONE |
| Product-state control | 2 | X on qubit 0 | 512 | `01a25e53-5bb5-7105-a8dd-a90fd37a10ad` | `01: 512` | DONE |

Total: 1,536 simulator shots. All three jobs returned `JobStatus.DONE`. The Bell and GHZ results show the expected correlated outcome families; the control produced the expected deterministic bitstring under Qiskit's displayed classical-bit ordering. These results demonstrate successful SDK submission, retrieval, and basic circuit behavior on the simulator only. They do not measure physical-device noise, establish quantum advantage, or provide a cryptanalytic capability.

The raw report is preserved at `reports/ionq_simulator_validation_2026-12-10.json`. This run is separate from the earlier 5 December simulator run documented above. Do not conflate the two sets of job IDs.

The execution emitted an `IonQTranspileLevelWarning` noting that the installed integration's default optimization level is 2 and that IonQ recommends level 0–1 for QIS circuits. The jobs nevertheless completed. A future controlled comparison should explicitly transpile at optimization level 1 and record the transpiled circuit/gate counts before comparing results; this follow-up has not yet been run.

No physical QPU jobs were submitted, no hardware credits were used, and no claim is made here about account-specific billing. The application remains unsubmitted pending IonQ's written clarification of independent-researcher eligibility and the applicable non-commercial/publication terms.
