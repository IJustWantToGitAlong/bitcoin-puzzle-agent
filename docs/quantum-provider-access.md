# Quantum hardware provider access strategy

Last checked: 2026-11-21. Re-checked official Open Quantum account/credit documentation and IBM Open Plan quota pages. Re-check provider terms before every hardware submission; access plans, credits, target availability, and prices change.

This project should pursue every legitimate no-cost or sponsored route to real QPU time. A free developer account is not necessarily free hardware access. The system must distinguish physical QPU execution from simulators and must never submit a job to a billable target unless the user has explicitly approved that cost.

## Provider matrix

| Provider / program | Free physical QPU? | Eligibility / status | Practical route |
|---|---|---|---|
| **Open Quantum (Quantum Rings)** | **Yes: $50 of free Public Compute credits, claimable every 90 days; no credit card according to official docs** | Individual signup; no separate vendor accounts. Credits are advertised for physical QPUs from IonQ, Rigetti, IQM, and AQT. Confirm the credit appears in the dashboard and that the selected QPU/task cost is covered before submitting. Provider, region, credit expiry/refresh details, and current availability are account/live-target dependent. | **Best newly verified alternative route.** Prefer a small Bell circuit on a physical target such as AQT IBEX Q1; cost preview first, use only confirmed credits, no paid fallback. API: Open Quantum SDK/OpenQASM; credential method uses client ID and client secret. |
| **IBM Quantum Credits** | Yes, if awarded | Institutional program; application must be led by a faculty member or research lead at an eligible institution. Utility-scale (>~30 qubits) research, typically 5–10 hours. | Only if an eligible PI/research institution is available. |
| **IonQ Quantum Cloud** | No general free-QPU entitlement with ordinary signup | Simulator is free. Research Credits up to $10,000 require a verifiable graduate student/faculty member at an accredited institution in a supported country; application and approval required. | Apply only with legitimate academic eligibility; award can be used direct or via cloud partner. |
| **D-Wave Leap self-signup** | Limited physical-QPU demos (one minute of solver access/month reported by official support); no arbitrary-job API access | Self-signup Trial/Developer accounts can run selected QPU demos but do not receive API tokens for custom solver submissions. | Use official demos only; this is not a custom experiment route. LaunchPad is a separate application. |
| **D-Wave Quantum LaunchPad** | Yes, for accepted applicants | Exclusive application; accepted applicants receive a 3-month trial, real annealing/hybrid access, and expert support. Professional/educational email and project proposal required; acceptance not guaranteed. | Potential application only for a valid annealing/hybrid optimization experiment. It is not a Shor implementation. |
| **D-Wave Voyager** | Yes, for accepted institutional groups | Universities, non-commercial research labs, or industry associations; program is for teaching/workshops/hackathons. | Requires qualifying group; not a personal account entitlement. |
| **Amazon Braket** | No general Free Tier QPU entitlement | Local simulator is free; AWS Free Tier advertises managed simulator time (1 hour/month for 12 months). QPUs are billed per task and shots; current price includes $0.30/task plus device shot charges. | QPU only with awarded research credits or explicit spend approval. CloudBank/AWS research credits require application. |
| **Azure Quantum** | **Potential $500 Quantum credits; conditional and not account-verified** | Microsoft's public blog says all users are eligible for $500 Quantum credits and describes using them with available Quantinuum QPUs. Current offer status, target/region, subscription, and balance must be checked in the workspace. Azure storage/infrastructure may incur charges; expiry must be confirmed in the workspace. Additional research credits up to $10,000 are application-based. | Only consider a QPU when the workspace visibly shows the credit, Quantinuum target is included, expiry and billing are understood, and all infrastructure charges are covered. No dispatch from this project until verified. |
| **Azure Quantum research credits** | Yes, if awarded | Additional research credits up to $10,000 for eligible organizations/projects; approval and provider terms apply. | Sponsored route; do not assume an award. |
| **AQT Testbed** | Historically no-cost for accepted published research | User Program is restructuring and has no usual open call. Non-proprietary work intended for publication; academia, industry, and government collaborations. | Contact aqt@lbl.gov or its current form to ask whether a project can be considered. |
| **CloudBank / ACCESS** | Potentially, through an awarded allocation | U.S.-based researchers at eligible institutions; Explore up to $10,000/year, Discover $37,500, Accelerate/Maximize $75,000. Requires cost estimate and PI/co-PI CV/resume; grant info if applicable. Community requests are generally $500–$1,000 (maximum $2,500) and require an eligible PI. Unaffiliated researchers should contact CloudBank for eligibility. | Sponsored multi-cloud route only with a qualifying PI; no automatic personal entitlement. |
| **Haiqu Academic Program** | Platform access may be free; QPU usage funding is not confirmed | Free SDK/platform access is application-based and asks for institution/research group. Backend connections include IBM/IonQ/IQM/Rigetti/OQC; QPU budget control is provided, but provider usage is not stated to be free. AWS compute credits require proposal/approval. | Verify the exact physical-QPU credit and billing arrangement before applying or dispatching. |
| **Google Quantum AI / Willow Early Access** | Yes, selected research partners only | Proposal-based cohort with institutional/employer eligibility and a dedicated research-group member. May 15, 2026 deadline passed; decisions have been notified. Google QCS hardware is restricted to approved groups/sponsors. | Monitor future calls; not a current individual route. |
| **NERSC QCAN — IBM QIC** | Yes, selected projects | 2026 call offered up to 6 months and typically up to 60 minutes/28 days. Late submissions after May 30 were rolling only while resources remained; institution agreement required. Remaining allocation is unconfirmed. | Check if any residual 2026 allocation remains; requires DOE-aligned published research and an institution. |
| **NERSC QCAN — QuEra Aquila/Gemini** | Yes, selected Aquila projects; Gemini Stage B | 2026 call closed February 28. Aquila awards up to 12.5 hours Stage A and 25 Stage B; Gemini Stage A was simulation-only and up to 10 Stage B hours. Projects must be open research and align with DOE mission; project period ends 2026. | Closed; monitor the next call. |
| **Sandia QSCOUT** | Historically yes, approved non-proprietary projects | No-fee user projects were available worldwide. DOE funding redirection announced discontinuation by end of FY2026; as of Nov 19 the announced period has passed and this is not a current open program. | Email qscout@sandia.gov only to verify whether the program is closed or any short project remains possible. |
| **Rigetti / Quantinuum direct or Azure** | No verified general free-QPU account | Hardware is pay-as-you-go or subscription unless credits/awards cover it; simulators are free. Azure provider billing and regional eligibility apply. | Simulator first; hardware only with confirmed credits or approved funding. |

## Current priorities

1. **Open Quantum:** first alternative gate-model access route to verify in the user's own dashboard. Claim the $50 Public Compute credit, verify target is physical, and confirm cost fits before any QPU dispatch.
2. **IBM Open Plan:** continue only small Bell-state characterization after the IBM dashboard confirms available runtime/credits; the workflow remains manual-only.
3. **Azure Quantum credits:** still potentially accessible, but verify credit balance, supported provider/region, and storage billing first.
3. **D-Wave LaunchPad:** a possible application if we can justify a scientifically meaningful annealing/hybrid optimization experiment. It cannot run Shor.
4. **AQT / QSCOUT / CloudBank / NERSC:** pursue only through legitimate research routes. AQT is restructuring, QSCOUT's announced discontinuation period has passed, and 2026 NERSC calls have deadlines in the past; availability must be confirmed.
5. **Google / IBM Credits / IonQ Research Credits / Haiqu:** institution-dependent; do not claim eligibility without an actual sponsor/affiliation.

## Verified official references

- IBM Open Plan quota and plans: https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview
- IBM Open Plan promotion / ibm_kingston: https://www.ibm.com/quantum/blog/open-plan-updates
- IBM Quantum Credits eligibility: https://www.ibm.com/quantum/quantum-credits
- IonQ Research Credits: https://ionq.com/programs/research-credits/call-for-proposals
- D-Wave Leap API/trial limitation: https://docs.dwavequantum.com/en/latest/leap_sapi/
- D-Wave Trial API-token restriction / one-minute demo: https://support.dwavesys.com/hc/en-us/community/posts/32226980341911-why-individual-application-could-not-be-passed-to-use-free-token
- D-Wave LaunchPad: https://www.dwavequantum.com/quantum-launchpad/
- D-Wave Voyager: https://www.dwavequantum.com/quantum-voyager/
- Amazon Braket Getting Started: https://aws.amazon.com/braket/getting-started/
- Amazon Braket pricing: https://aws.amazon.com/braket/pricing/
- Azure Quantum overview: https://learn.microsoft.com/en-us/azure/quantum/overview-azure-quantum
- Azure provider pricing: https://learn.microsoft.com/en-us/azure/quantum/pricing
- Azure Quantum credit FAQ: https://learn.microsoft.com/en-us/azure/quantum/credits-faq
- Open Quantum platform: https://www.openquantum.com/about
- Open Quantum product/credit page: https://www.quantumrings.com/openquantum
- Open Quantum SDK docs: https://docs.openquantum.com/
- Open Quantum QPU backend list: https://docs.openquantum.com/getting-started/overview/
- AQT/Quantum Rings partnership: https://www.aqt.eu/quantum-rings-and-aqt-partner-to-bring-the-ibex-q1-trapped-ion-quantum-computer-to-open-quantum-platform/
- AQT User Program: https://aqt.lbl.gov/about-aqt/collaborate-with-us/
- CloudBank ACCESS allocation guide: https://www.cloudbank.org/training/access-cloudbank-research
- CloudBank eligibility and community requests: https://www.cloudbank.org/training/cloudbank-community
- Haiqu Academic Program: https://www.haiqu.ai/academic
- Google Willow Early Access: https://quantumai.google/willowearlyaccess
- Google Hardware access: https://quantumai.google/cirq/google/access
- NERSC IBM QIC call: https://www.nersc.gov/news-and-events/news/2026-cfp-ibm-quantum-innovation-center
- NERSC QIS@Perlmutter GPU program: https://www.nersc.gov/what-we-do/resources/quantum-computing-access/qis-perlmutter
- NERSC QuEra call: https://www.nersc.gov/news-and-events/news/nersc-issues-2026-call-for-proposals-for-neutral-atom-based-quantum-computing
- Sandia QSCOUT: https://www.sandia.gov/quantum/quantum-information-sciences/projects/qscout/

## Classical research compute (not QPU)

NERSC QIS@Perlmutter is a separate quantum-information research allocation for classical HPC: its 2026 call advertises up to 20,000 GPU node-hours for selected projects, with proposals accepted on a rolling basis after the March 1 full-consideration date. It is not free personal GPU access, does not include QPU time, and requires an appropriate open-research scope and institutional agreement when applicable. It is not an appropriate allocation route for Puzzle #71 key search; only general quantum-algorithm/resource-estimation work on toy instances would be within this project's research scope.

## Execution policy

1. Maintain a provider adapter layer and common experiment/result schema. Store provider, device, SDK/compiler versions, circuit hash, transpiled circuit metadata, shots, job/task ID, timestamp, calibration context, raw counts/observables, and billing/quota metadata.
2. First run every candidate experiment on local simulators. Use physical QPUs only for questions that require real-device noise, connectivity, calibration, timing, or architecture-specific behavior.
3. Do not assume qubits from different vendors can be pooled into one coherent processor. Coordinate independent jobs and compare their results with common statistical methods.
4. Do not submit to a QPU until the exact target is confirmed as physical hardware, the account's remaining free/grant quota is known, and the expected cost is explicitly zero or covered by a verified award. Never rely on marketing language such as 'free account' as proof of free QPU execution.
5. No account-limit evasion, duplicate accounts, paid fallbacks, or automatic spending. Never ask the user to paste API keys into chat; use repository secrets or a secure provider credential mechanism.
6. For annealing hardware, design only mathematically valid Ising/QUBO or hybrid optimization experiments and compare against classical baselines. Do not conflate annealing with universal gate-model quantum algorithms.
7. Pursue academic/research programs only with truthful eligibility and project claims. The project must not claim to solve Bitcoin Puzzle #71 or imply near-term cryptanalytic capability without evidence.


## Update: Microsoft Azure Quantum credits (checked 20 Nov 2026)

Microsoft's March 2023 public blog states **all users are eligible for $500 in Azure Quantum credits**, and specifically describes using those credits for available Quantinuum QPUs. The offer is old enough that the current account balance, supported target, region, and expiry must be verified; treat it as a **potential** no-cost QPU route, not guaranteed entitlement. This is distinct from Azure Free Account credits.

- Microsoft blog (all users eligible for $500 Quantum credits; Quantinuum QPU): https://quantum.microsoft.com/en-us/insights/blogs/azure-quantum-unlocks-the-next-generation-of-hybrid-quantum-computing
- Azure provider pricing and targets: https://learn.microsoft.com/en-us/azure/quantum/pricing
- Azure QPU availability and account requirements: https://learn.microsoft.com/en-us/azure/quantum/azure-quantum-common-issues

**Practical verification steps (user-held account only):**

1. Create/sign into Azure; create an Azure Quantum workspace only if the user is comfortable with the required subscription/billing setup. Workspace creation can require a pay-as-you-go subscription.
2. In the workspace's Credits/Providers view, confirm the actual $500 Quantum Credits balance, whether Quantinuum is covered, expiry date, and supported target in the selected region. If credits do not appear, stop.
3. Review the selected target's current price, quota, and storage/infrastructure billing. Credits may cover QPU charges while storage or Azure infrastructure remains billable; budgets/alerts are not hard spending caps.
4. Do not launch a job if any charge can fall outside confirmed credits or the billing safeguards are unclear. Keep credentials in Azure/GitHub secret storage, never chat.

This route is **not authorized for automatic dispatch yet**: no Azure workspace, credit balance, provider authorization, quota, or billing protections have been verified for this account.

## New access route: Open Quantum Public Compute (checked 21 Nov 2026)

Official Open Quantum/Quantum Rings documentation advertises **$50 of free quantum compute credits claimable every 90 days**, with no credit card required. The Public Compute network exposes physical QPUs from IonQ, Rigetti, IQM, and AQT through a single SDK/web portal; Public Compute is advertised as half the cost of Private Compute. This is a vendor/platform offer and must be verified in the user's live account before any job.

**Practical account verification:**

1. Create a free account at https://www.openquantum.com/ and claim the credit from the dashboard.
2. Confirm the credit balance, refresh/expiry policy, and that the selected target is a **physical QPU** rather than a simulator.
3. Open the cost preview for a small Bell-state circuit. Confirm total cost is within the free balance and no paid/overage billing is enabled. Stop if credits are missing or a charge can occur.
4. The SDK documents `openquantum-sdk` and client-credentials authentication. The platform exposes client ID/secret; store them in GitHub Actions secrets (suggested names `OPENQUANTUM_CLIENT_ID` and `OPENQUANTUM_CLIENT_SECRET`) only after account setup. Never paste credentials into chat or commit them.
5. Select a device from live backend discovery rather than hard-coding a stale ID. AQT IBEX Q1 is a 12-qubit trapped-ion target; IonQ, IQM, and Rigetti provide separate architectures for cross-device comparison.
6. First experiment should be a small Bell-state circuit (e.g., 256–512 shots) and a schema-normalized report, not a cryptographic circuit.

The access route is promising but **not yet cleared for project dispatch**: no user account, claimed credits, credentials, live target status, cost preview, or billing configuration has been verified. Do not create an automatic workflow or submit a job until these are confirmed.
