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


## IonQ follow-up response and bounded ECC benchmark — 9 December 2026

The earlier sections above preserve the chronology as it stood on 5 December. IonQ Developer Relations replied on 6 December with the following clarifications:

- Independent applicant form fields: use "Independent researcher" for both organization and job title, and the GitHub profile as the profile link. Use the application form rather than email.
- Eligible scope: non-commercial research, resource estimates, and small demonstrations of quantum algorithms for elliptic-curve cryptography can fit the program. IonQ explicitly said credits must not be used to pursue the Bitcoin Puzzle #71 prize. Keep those efforts separate.
- Publication/ownership: IonQ does not issue separate written permissions or interpret the Access Agreement for individual applicants. IonQ said grantees in practice publish openly, retain their own code, and acknowledge the program and provide a short closeout report. The applicant has not accepted the Access Agreement or marketing permission; those terms still require the applicant's own review.
- Cost: awarded credits are applied directly to the IonQ Quantum Cloud account; jobs that remain within the awarded credits cost nothing, and no third-party cloud provider is required.
- Remaining application gap: the original Bell/GHZ/control suite is only a hardware smoke test. IonQ requested a specific follow-on elliptic-curve circuit, its qubit and two-qubit gate counts, shots, a simulator job ID, and the hardware-specific question.

On 8 December, the applicant replied confirming that the Research Credits work would be limited to non-commercial ECC research and that Puzzle #71 prize-seeking would remain separate. The applicant also committed to the form-field instructions above and to preparing the requested follow-on circuit. No application has been submitted.

### Proposed bounded follow-on: F17 toy subgroup lookup-oracle test

The repository now includes:

- `scripts/ionq_f17_oracle_benchmark.py`
- `docs/ionq-f17-toy-oracle-benchmark.md`

This uses the existing exhaustively checked F17 reversible subgroup lookup oracle for the toy curve `y^2=x^3+x+4 (mod 17)`, with `P=(4,2)`, `Q=3P=(16,6)`, and the test input `u=v=1`. The expected output is subgroup coordinate 4, displayed by Qiskit as `100`.

Circuit specification:

| Metric | Value |
|---|---:|
| Logical qubits | 13 |
| X gates in oracle | 486 |
| CX gates in oracle gate list | 0 |
| CCX / Toffoli gates in oracle | 729 |
| Total logical oracle gates | 1,215 |
| Standard decomposition estimate | 4,374 CX-equivalent two-qubit gates |
| Proposed shots | 512 |
| Expected ideal output | `100` on every shot |

The 4,374 figure is the six-CX-per-Toffoli standard decomposition estimate, not the final IonQ-native two-qubit gate count. When explicitly submitted to `ionq_simulator`, the script records the backend-transpiled operation counts and actual job ID. The script has no QPU target or paid fallback. Its default mode only builds a local report and submits nothing.

**Important limitation:** this is a classically precomputed lookup oracle, not reversible affine point-addition arithmetic and not a complete Shor ECDLP circuit. It does not discover the discrete logarithm. The hardware-specific question would be the observed output-error rate/noise for this particular 13-qubit reversible toy oracle compared with the ideal simulator—not cryptanalytic capability or secp256k1 performance.

No IonQ job has yet been submitted for this new circuit, so no job ID or simulator result is claimed. The earlier Bell/GHZ/control job IDs do not satisfy this new-circuit requirement. The simulator run must complete and its actual report be added before the application is submitted.

The repository's separate composed F17 arithmetic point-addition prototype is much larger (158 qubits, 20,599,458 X/CX/CCX gates) and is not being represented as a near-term IonQ hardware request. Neither toy circuit is a secp256k1 attack or a Puzzle #71 prize effort.

### Billing and authorization gate

No Research Credits application has been submitted, no credits have been awarded, no Access Agreement or marketing permission has been accepted, and no QPU job is authorized. Even if credits are awarded, do not submit a hardware job until the target, quota, expiry, and zero out-of-pocket billing path are confirmed and the user explicitly authorizes the run.


## F17 offline validation update — 10 December 2026

The new F17 benchmark script now performs an ideal local Qiskit BasicSimulator run before any optional IonQ submission. GitHub Actions run 6 completed successfully: the circuit built, the offline simulator returned the expected `100` bitstring for all 512 shots, the 13-qubit and logical gate inventory assertions passed, and the JSON report was uploaded as the `f17-oracle-resource-report` workflow artifact. This is local simulator validation only. No IonQ job ID exists yet for the F17 circuit, no QPU job was run, and no Research Credits application was submitted.

Workflow run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/48479095705
