# IonQ Research Credits — application preparation draft

**Status:** Draft only. Not submitted. Do not accept program terms or request/launch hardware jobs until IonQ answers the eligibility and terms questions below in writing.

## Proposed project title

Reproducible Characterization of Small Quantum Circuits Across IonQ Simulation and QPU Hardware

## Applicant profile

- Applicant type: Independent researcher (subject to IonQ confirming the correct application route).
- Organization: `Independent researcher` (per Vadim Karpusenko's written instructions on 6 December 2026).
- Job title: `Independent researcher` (per the same instructions).
- Profile URL: the applicant's GitHub profile, as Vadim instructed. Do not invent an institutional affiliation.
- Public project repository: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent
- Contact email: Use the authenticated applicant's IonQ account email in the application; do not publish it in this repository.

## Project summary

This proposed, bounded study will characterize reproducible quantum circuits across IonQ's simulator and, only if credits are approved, one IonQ QPU. It includes three small baseline circuits (Bell, GHZ, and product-state control) and a more substantive 29-qubit logical F17 elliptic-curve exceptional-case predicate. The baseline circuits have completed 512-shot simulator runs. The F17 predicate has completed two 2,048-shot simulator runs with actual job IDs, raw counts, SDK versions, and compiled gate counts recorded in the repository.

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

## Additional simulator evidence: F17 elliptic-curve predicate

A separate, reproducible reversible predicate benchmark was run twice on `ionq_simulator`, at 2,048 shots per run. It uses the toy curve `y^2 = x^3 + x + 4 (mod 17)` and coherently toggles an output flag when the input point equals the order-two point `(3,0)`. It is not secp256k1, not a full point adder, not Shor's algorithm, and not a Bitcoin Puzzle #71 attack.

| Run | Job ID | Shots | Counts | Correlated fraction |
|---|---|---:|---|---:|
| First | `01a27157-9b32-7106-a30f-a0f808d8cb20` | 2,048 | `00: 1,032; 11: 1,016` | 1.000 |
| Repeat | `01a27173-6b4b-7667-a055-989aaa78c454` | 2,048 | `00: 1,061; 11: 987` | 1.000 |

The circuit has 29 logical wires; 20 were active before compaction, but IonQ-target transpilation still produced a 29-qubit submitted circuit. The compiled circuit contained 91 two-qubit operations (51 `csx`, 40 `cx`), plus 34 `z`, 17 `x`, 17 `sdg`, one `h`, and two measurements. The two runs returned only the expected `00` and `11` outcomes. These are ideal simulator results, not physical QPU results.

## Proposed credit request and bounded work

**Requested allocation:** Ask IonQ to recommend the smallest available credit allocation sufficient to repeat the three baseline circuits on one named QPU (up to 512 shots each) and evaluate the F17 predicate on that same QPU (up to 2,048 shots), with only the minimum repeat IonQ considers necessary. Do not enter an invented dollar amount or approve any charge. Ask IonQ to state the covered QPU, credit amount, expiration, shot/job limits, and whether compilation or queue-related costs are covered.

**Planned work, conditional on written approval:**
1. Freeze and publish circuit definitions and the simulator baseline.
2. Record SDK/compiler versions, transpilation settings, native gate counts, and circuit depth. IonQ's SDK emitted a warning that optimization level 0–1 is recommended for QIS circuits; a follow-up baseline with optimization level 1 should be completed and documented before hardware comparison.
3. Run the same circuits on one named QPU only after confirming the approved credit allocation and zero out-of-pocket billing path.
4. Preserve job IDs, raw counts, timestamps, device/calibration metadata, and all relevant settings.
5. Compare distributions and correlations with uncertainty estimates; report limitations and any failed or incomplete runs.

## Scope separation and eligibility disclosure

The public repository also contains a separate Bitcoin Puzzle #71 research track. In his 6 December 2026 reply, Vadim confirmed that resource estimates and small demonstrations of quantum algorithms for elliptic-curve cryptography fit the non-commercial research scope, but using IonQ time to pursue the Bitcoin Puzzle #71 prize does not. The applicant has acknowledged this boundary and will not use Research Credits to search for private keys, attack the puzzle, develop a prize-winning strategy, or conduct work directed at claiming the prize.

The application must disclose that the repository contains both tracks. It should describe the funded work narrowly as a standalone, non-commercial circuit-characterization and resource-estimation study. Do not conceal the repository's contents or imply that the entire repository is exclusively devoted to this study. If the application reviewer requires a separate repository or workspace, ask for that direction before proceeding.

## Questions that must be answered before submission or acceptance

1. The applicant will follow Vadim's written instructions: enter `Independent researcher` for both organization and job title, and use the applicant's GitHub profile as the profile link. If the live form has changed, ask IonQ before submitting.
2. Is this narrowly scoped, non-commercial circuit-characterization study eligible when its public repository also contains a separately maintained Bitcoin Puzzle #71 research track, which will not use IonQ credits?
3. What are the exact credit amount, covered QPU, expiration, job/shot limits, and billing protections? Is there any possibility of out-of-pocket charges?
4. Do the current terms restrict publication of benchmark/evaluation results or require prior written consent? Can the applicant publish methods, code, raw counts, analysis, and negative results independently?
5. Is any marketing/publicity permission mandatory, and can it be declined without affecting eligibility?
6. Please confirm in writing that credits cannot be used for the Puzzle #71 prize effort and clarify the permitted boundary for this separate circuit-characterization study.

## Draft application abstract

I propose a small, reproducible study of quantum-circuit behavior across IonQ simulation and, if an appropriate Research Credits allocation is approved, a physical trapped-ion QPU. The benchmark includes a two-qubit Bell pair, a three-qubit GHZ state, a product-state control, and a 29-qubit logical reversible predicate on a toy elliptic curve over F17. The baseline circuits have completed 512-shot simulator runs, and the F17 predicate has completed two 2,048-shot simulator runs with actual job IDs, raw counts, and compiled operation counts preserved in the public repository. The proposed hardware work will compare the same circuits' outcome distributions, correlations, repeatability, and device/calibration context. This is exploratory, non-commercial research in quantum systems characterization and small elliptic-curve circuit resource estimation. It makes no claim of quantum advantage or practical cryptographic capability and will not use IonQ credits to pursue the Bitcoin Puzzle #71 prize. No hardware work will begin until the allocation, covered device, terms, and zero out-of-pocket billing path are confirmed in writing.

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
