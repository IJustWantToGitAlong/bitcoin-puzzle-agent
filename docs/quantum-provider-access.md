# Quantum provider access and dispatch safeguards

Last reviewed: 2026-12-09. This document records the project's current access policy and the evidence already on file. Provider terms and program availability change; re-check official terms only if the owner asks to reconsider a route.

## Non-negotiable project policy

- Prefer offline Windows/Podman CPU work, local open-source simulators, mathematical analysis, source archaeology, and public-repository GitHub Actions.
- **AWS is permanently excluded by owner instruction. Do not research, recommend, configure, create, access, or use AWS accounts, Amazon Braket, AWS credits, AWS free tiers, AWS billing, or AWS compute. Do not revisit this exclusion unless the owner explicitly reverses it.**
- No cloud compute, rented GPUs, paid APIs, subscriptions, trial-credit experiments, billing profiles, payment methods, or QPU jobs without explicit owner approval.
- Even a genuinely free physical-QPU job requires explicit approval for that specific submission. Previous general authorization does not override this rule.
- Never enable paid fallback, auto-refill, reservations, or billing controls. Never change account settings, secrets, permissions, or billing.
- Never ask for raw API keys in chat. Credentials, if later authorized, belong only in the provider's secure local credential store or an owner-approved secret manager.
- Never add a provider to automatic dispatch merely because an account, SDK, simulator, trial, or credit offer exists.
- A QPU result must be labeled as physical hardware. Local simulation, ideal simulation, theoretical estimates, and third-party claims must remain distinct.

## Provider access matrix

| Provider / route | What is established | Current project decision |
|---|---|---|
| **IBM Quantum Open Plan** | Historical repository records document ibm_kingston Bell-state acquisitions. The last recorded owner dashboard snapshot is 2026-11-30 and showed 4.02 RUs remaining (about 241 seconds); the local guard reserves 600 seconds and is disabled. The snapshot is stale. The owner has also reported losing free IBM program access. | **No jobs.** Treat entitlement and quota as unavailable until the owner independently confirms otherwise. The old snapshot is not authorization. Any future job requires explicit per-submission approval and a fresh quota check. |
| **IonQ Research Credits / IonQ Cloud** | A December 2026 email from IonQ DevRel said independent researchers may apply. The formal application form's institutional-profile fields remain in tension with that email. Hardware credits are not awarded; simulator access is not physical hardware access. | **No application and no jobs.** Eligibility remains unresolved; no credits or zero-cost physical execution are established. Do not reply to correspondence or submit an application without approval. |
| **Open Quantum** | Earlier project notes described a promotional Spark-credit offer and provider-neutral OpenQASM/result handling. An advertised credit balance is not project authorization and may have expiry, quote, or paid-fallback conditions. | **No account setup, quote, or job.** No trial-credit use, auto-refill, purchased credits, or paid fallback. |
| **IQM Resonance** | Earlier notes described a Starter offer, but the user's account, current free balance, eligible device, and exact zero-cost execution terms are not verified. | **No account setup or jobs.** A public Starter offer is not authorization. |
| **Quantum Inspire / QuTech** | Individual registration and simulator access are documented in prior notes; the precise zero-cost physical-QPU entitlement and approval path were not established. | **No jobs.** Treat physical execution as unavailable unless official terms and exact costs are confirmed and the owner explicitly approves a specific run. |
| **D-Wave Leap / LaunchPad / Voyager** | D-Wave annealers and hybrid solvers are a different computational model from gate-model processors. They do not directly implement Shor's gate-model ECDLP algorithm. Trial, course, or application access does not imply unlimited custom-QPU execution. | **No account setup or jobs.** Research-only. Any future annealing experiment must have a justified optimization mapping, verified zero-cost entitlement, and explicit per-job approval. |
| **AQT / Berkeley Lab testbed** | AQT is a trapped-ion hardware route. Berkeley Lab's AQT testbed is a separate institutional collaboration path; it is not interchangeable with commercial AQT access through another platform. | **Research-only.** Institutional collaboration and eligibility may be investigated, but do not contact, apply, or submit without approval. |
| **CloudBank / ACCESS** | Prior notes indicate institutional affiliation and organizational-email requirements for allocations. An allocation ceiling is not a guaranteed QPU credit or a guarantee that all infrastructure is covered. | **No application or compute.** No institutional affiliation is assumed. Any collaboration requires owner approval and a complete no-cost scope. |
| **Haiqu Academic Program** | Prior notes indicate an application-based academic/research-group route. Platform or SDK access does not establish that the underlying provider's physical-QPU charges are waived. | **No application or jobs.** Institutional eligibility and complete zero-cost physical execution are unverified. |
| **Azure Quantum partner targets** | Partner targets, regions, quotas, and billing vary. A free Azure account or simulator does not establish free physical-QPU execution. | **No account setup or jobs.** No free individual physical-QPU entitlement is currently verified for this project. |
| **Other public/open programs** | No provider is presumed free based on marketing language, credits, a simulator, or an SDK. | Research-only until eligibility, physical target, exact quota, expiry, billing safeguards, credentials, and owner approval are all established. |

## Portable experiment and result policy

- Keep circuit descriptions and result normalization provider-neutral where practical.
- Maintain separate adapters for gate-model devices and annealers; never imply that different QPUs can be pooled into one processor.
- Compare architectures by scheduling separate jobs and analyzing results under a common, documented schema.
- Record backend, calibration timestamp, shots, repetitions, circuit/transpilation metadata, queue/runtime fields when available, raw counts, uncertainty method, and provenance.
- Do not compare simulator output with physical-QPU measurements as if they were the same evidence.
- Existing Bell QASM and provider-neutral result-adapter tests establish software portability only. They do not establish provider access or hardware execution.

## Authorized local research

Permitted without cloud access:

1. Offline Windows/Podman CPU experiments.
2. Local open-source simulators such as Qiskit Aer, Cirq, PennyLane, and Stim, installed and run locally.
3. Exact small-field reversible arithmetic, exhaustive basis-state checks, phase/ancilla verification, and independent classical reference implementations.
4. Literature/resource-estimate reproduction using published data, with assumptions and source versions retained.
5. Public GitHub Actions for repository tests and reproducible CI; no external paid compute or cloud hardware dispatch.

A simulator does not provide real-QPU speedup and does not solve Bitcoin Puzzle #71.

## Research integrity and safety

- Do not run a private-key or candidate-scalar search, generate/store candidate private keys, or construct/sign transactions.
- Do not bypass provider quotas, terms, billing controls, or account limits.
- Do not claim a puzzle solution without independently verifiable evidence.
- Report commits, workflow status, artifacts, measured local results, simulations, theoretical estimates, provider blockers, and the next reproducible milestone.
