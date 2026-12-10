# IonQ Research Credits — application preparation draft

**Status:** Draft only. Not submitted. Do not accept program terms or request/launch hardware jobs until IonQ answers the eligibility and terms questions below in writing.

## Proposed project title

Reproducible Characterization of Small Quantum Circuits Across IonQ Simulation and QPU Hardware

## Applicant profile

- Applicant type: Independent researcher (subject to IonQ confirming the correct application route).
- Organization / institution: Do not enter a fabricated affiliation. Ask IonQ how an unaffiliated applicant should complete this required field.
- Institutional profile URL: Not applicable unless IonQ provides an alternative for independent researchers.
- Public project repository: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent
- Contact email: Use the authenticated applicant's IonQ account email in the application; do not publish it in this repository.

## Project summary

This proposed, bounded study will characterize how a small set of reproducible quantum circuits behave across IonQ's ideal simulator, available noisy simulation, and (only if credits are approved) one IonQ QPU. The initial circuit set consists of a two-qubit Bell pair, a three-qubit GHZ state, and a two-qubit product-state measurement control. Each circuit has already been run on the IonQ simulator at 512 shots, with actual job IDs and raw measurement counts recorded in the repository.

The hardware phase would repeat the same circuit definitions and shot budget on one named IonQ QPU, then compare raw outcome distributions, correlation measures, uncertainty, and repeatability. The goal is educational quantum-systems characterization and reproducible reporting—not a claim of quantum advantage or a cryptographic attack.

## Completed simulator evidence

A second validation run completed on 9 December 2026 Pacific time (timestamps recorded as 10 December UTC). All jobs used `ionq_simulator`, 512 shots each, and returned DONE.

| Circuit | Qubits | Main gates | Shots | Job ID | Counts |
|---|---:|---|---:|---|---|
| Bell pair | 2 | H, CNOT | 512 | `01a25e53-2740-742c-a394-b00eaac1ae34` | `00: 254, 11: 258` |
| GHZ state | 3 | H, CNOT, CNOT | 512 | `01a25e53-42a2-7053-9b78-070d92f37a4c` | `000: 253, 111: 259` |
| Product-state control | 2 | X | 512 | `01a25e53-5bb5-7105-a8dd-a90fd37a10ad` | `01: 512` |

Software environment: Python 3.15.2, Qiskit 2.6.3, qiskit-ionq 1.1.1. Raw report: `reports/ionq_simulator_validation_2026-12-10.json`.

These are simulator results only. No physical QPU was used. The results show expected ideal correlations and deterministic control behavior; they do not establish hardware performance or quantum advantage.

## Proposed credit request and bounded work

**Requested allocation:** Ask IonQ to recommend the smallest available credit allocation sufficient for one controlled run of the three circuits on one named QPU, at up to 512 shots per circuit, plus any minimal repeat required by IonQ for a meaningful comparison. Do not enter an invented dollar amount or approve any charge. Ask IonQ to state the covered QPU, credit amount, expiration, shot/job limits, and whether compilation or queue-related costs are covered.

**Planned work, conditional on written approval:**
1. Freeze and publish circuit definitions and the simulator baseline.
2. Record SDK/compiler versions, transpilation settings, native gate counts, and circuit depth. IonQ's SDK emitted a warning that optimization level 0–1 is recommended for QIS circuits; a follow-up baseline with optimization level 1 should be completed and documented before hardware comparison.
3. Run the same circuits on one named QPU only after confirming the approved credit allocation and zero out-of-pocket billing path.
4. Preserve job IDs, raw counts, timestamps, device/calibration metadata, and all relevant settings.
5. Compare distributions and correlations with uncertainty estimates; report limitations and any failed or incomplete runs.

## Scope separation and eligibility disclosure — requires IonQ confirmation

The public repository also contains a separate Bitcoin Puzzle #71 research track. The applicant has previously agreed with IonQ Developer Relations to keep any Research-Credits-funded work separate from pursuing the Puzzle #71 prize. This proposed quantum-circuit characterization study would not use credits to search for private keys, attack the puzzle, develop a prize-winning strategy, or conduct work directed at claiming the prize.

Because the repository contains both tracks, ask IonQ to confirm in writing whether the proposed standalone circuit-characterization project is eligible when hosted in this mixed-purpose public repository, and whether IonQ requires a separate repository/project workspace or any additional separation. Do not conceal the repository's contents or imply that the entire repository is exclusively devoted to this study.

## Questions that must be answered before submission or acceptance

1. Can an unaffiliated independent researcher apply, and what should be entered for the required organization/institution and institutional-profile fields?
2. Is this narrowly scoped, non-commercial circuit-characterization study eligible when its public repository also contains a separately maintained Bitcoin Puzzle #71 research track, which will not use IonQ credits?
3. What are the exact credit amount, covered QPU, expiration, job/shot limits, and billing protections? Is there any possibility of out-of-pocket charges?
4. Do the current terms restrict publication of benchmark/evaluation results or require prior written consent? Can the applicant publish methods, code, raw counts, analysis, and negative results independently?
5. Is any marketing/publicity permission mandatory, and can it be declined without affecting eligibility?
6. Please confirm in writing that credits cannot be used for the Puzzle #71 prize effort and clarify the permitted boundary for this separate circuit-characterization study.

## Draft application abstract

I propose a small, reproducible study of quantum-circuit behavior across ideal simulation, noisy simulation where available, and a physical trapped-ion QPU if an appropriate Research Credits allocation is approved. The initial benchmark comprises a two-qubit Bell pair, a three-qubit GHZ state, and a two-qubit product-state control. The simulator baseline has been completed with 512 shots per circuit and actual job IDs and raw counts preserved in a public repository. The proposed hardware work will use identical circuit definitions and a bounded shot budget to compare observed outcome distributions, correlation measures, repeatability, and device/calibration context. The project is exploratory educational research in quantum systems characterization; it makes no claim of quantum advantage or cryptographic capability. No hardware work will begin until eligibility, publication terms, credit coverage, and a zero out-of-pocket billing path are confirmed in writing.

## Draft email to IonQ Developer Relations

Subject: Independent researcher eligibility and scope clarification — simulator validation completed

Hello Vadim,

Thank you for explaining the Research Credits opportunity for independent researchers. I have now completed a second set of three IonQ simulator validations (Bell, three-qubit GHZ, and product-state control), each at 512 shots. All three jobs completed successfully. I have recorded the job IDs, raw counts, SDK versions, and report in the public project repository.

Before submitting an application, I would appreciate written clarification on a few points:

- I am not affiliated with a university or government research institution. What should I enter for the required organization and institutional-profile fields?
- The public repository contains a separate Bitcoin Puzzle #71 research track. As discussed, I will not use IonQ Research Credits for pursuing that prize. The proposed credit-funded work is limited to a standalone, non-commercial comparison of small circuit results across simulation and, if approved, one QPU. Is this separation acceptable, or would you prefer a separate repository/workspace?
- Could you confirm the exact credit coverage, eligible QPU, expiration, shot/job limits, and whether the proposed work can be completed with no out-of-pocket charges?
- Could you clarify the publication and benchmark-result provisions, including whether I may independently publish the circuit definitions, methods, raw counts, analysis, and results?
- Is the marketing/publicity permission mandatory, or may an applicant decline it?

I will not submit hardware jobs or accept program terms until these points are clear. I want to ensure the project is properly scoped and compliant.

Thank you for your guidance,

[Applicant name]

---

**Internal checklist — not an application submission**
- [ ] IonQ confirms independent-researcher application path.
- [ ] IonQ confirms the mixed-repository/separate-project arrangement is eligible.
- [ ] IonQ clarifies publication and marketing provisions in writing.
- [ ] Written credit allocation, target, expiry, and usage limits received.
- [ ] Zero out-of-pocket billing path verified.
- [ ] Applicant reviews and personally accepts any terms.
- [ ] Only then consider the bounded QPU comparison.
