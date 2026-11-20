# Quantum hardware provider access strategy

Last checked: 2026-11-20. Re-check provider terms before every hardware submission; access plans, credits, target availability, and prices change.

This project should pursue every legitimate no-cost or sponsored route to real QPU time. A free developer account is not necessarily free hardware access. The system must distinguish physical QPU execution from simulators and must never submit a job to a billable target unless the user has explicitly approved that cost.

## Provider matrix

| Provider / program | Free physical QPU? | Eligibility / status | Practical route |
|---|---|---|---|
| **IBM Quantum Open Plan** | Yes, up to 10 minutes per 28-day rolling window; eligible users may opt in to one-time 180 minutes for 12 months | Individual account. Promotion requires a non-trial account and 20 minutes of runtime within a 12-month period; opt-in required. It is not assumed active on this account. | Primary gate-model target. Check usage dashboard, promotion status, and remaining runtime before every job; default to 1,024 shots and 5 repetitions. |
| **IBM Quantum Credits** | Yes, if awarded | Institutional program; application must be led by a faculty member or research lead at an eligible institution. Utility-scale (>~30 qubits) research, typically 5–10 hours. | Only if an eligible PI/research institution is available. |
| **IonQ Quantum Cloud** | No general free-QPU entitlement with ordinary signup | Simulator is free. Research Credits up to $10,000 require a verifiable graduate student/faculty member at an accredited institution in a supported country; application and approval required. | Apply only with legitimate academic eligibility; award can be used direct or via cloud partner. |
| **D-Wave Leap self-signup** | Limited physical-QPU demos (one minute of solver access/month reported by official support); no arbitrary-job API access | Self-signup Trial/Developer accounts can run selected QPU demos but do not receive API tokens for custom solver submissions. | Use official demos only; this is not a custom experiment route. LaunchPad is a separate application. |
| **D-Wave Quantum LaunchPad** | Yes, for accepted applicants | Exclusive application; accepted applicants receive a 3-month trial, real annealing/hybrid access, and expert support. Professional/educational email and project proposal required; acceptance not guaranteed. | Potential application only for a valid annealing/hybrid optimization experiment. It is not a Shor implementation. |
| **D-Wave Voyager** | Yes, for accepted institutional groups | Universities, non-commercial research labs, or industry associations; program is for teaching/workshops/hackathons. | Requires qualifying group; not a personal account entitlement. |
| **Amazon Braket** | No general Free Tier QPU entitlement | Local simulator is free; AWS Free Tier advertises managed simulator time (1 hour/month for 12 months). QPUs are billed per task and shots; current price includes $0.30/task plus device shot charges. | QPU only with awarded research credits or explicit spend approval. CloudBank/AWS research credits require application. |
| **Azure Quantum** | **Potential first-workspace hardware credits; conditional and not account-verified** | Microsoft public materials describe $500 Azure Quantum credits for first-time workspaces / participating hardware providers; eligibility, provider/region availability and offer status must be checked in the actual workspace. Pay-as-you-go subscription may be required; Azure storage/infrastructure can incur charges. Older Microsoft guidance says credits expire after 6 months. Additional research credits up to $10,000 are application-based. | Only consider a QPU when the workspace visibly shows the credit, the target is included, and all storage/infrastructure charges and billing safeguards are understood. No dispatch from this project until verified. |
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

1. **IBM Open Plan:** continue only the small Bell-state characterization experiment. Hardware workflow is manual-only and requires a quota-confirmation checkbox; it will not auto-submit jobs.
2. **Azure Quantum credits:** potentially the most accessible additional gate-model route for a first-time account, but verify credit balance, supported provider/region, and storage billing first.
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

Microsoft's public Azure Quantum materials have described a **$500 Azure Quantum hardware-credit offer for first-time workspace users**, including credits for participating providers. This is distinct from the Azure Free Account credit. Because the offer documentation is older and provider/region availability varies, treat it as a **potential** no-cost QPU route, not as guaranteed account entitlement.

- Official Microsoft public offer/blog: https://azure.microsoft.com/en-us/blog/quantum/2022/03/21/explore-azure-quantums-diverse-and-growing-hardware-portfolio-for-free/
- Microsoft Quantum overview: https://quantum.microsoft.com/en-us/insights/blogs/azure-quantum-unlocks-the-next-generation-of-hybrid-quantum-computing
- Azure provider pricing and targets: https://learn.microsoft.com/en-us/azure/quantum/pricing
- Azure QPU availability and account requirements: https://learn.microsoft.com/en-us/azure/quantum/azure-quantum-common-issues

**Practical verification steps (user-held account only):**

1. Create/sign into Azure; create an Azure Quantum workspace only if the user is comfortable with the required subscription/billing setup. Workspace creation can require a pay-as-you-go subscription.
2. In the workspace's Credits/Providers view, confirm the actual $500 Quantum Credits balance, which provider(s) it applies to, expiry date, and supported target in the selected region. If credits do not appear, stop.
3. Review the selected target's current price, quota, and storage/infrastructure billing. Credits may cover QPU charges while storage or Azure infrastructure remains billable; budgets/alerts are not hard spending caps.
4. Do not launch a job if any charge can fall outside confirmed credits or the billing safeguards are unclear. Keep credentials in Azure/GitHub secret storage, never chat.

This route is **not authorized for automatic dispatch yet**: no Azure workspace, credit balance, provider authorization, quota, or billing protections have been verified for this account.
