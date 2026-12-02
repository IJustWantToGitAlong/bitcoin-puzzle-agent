# Quantum hardware provider access strategy

Last checked: 2026-12-01. Re-checked official IQM Resonance Starter pricing, Open Quantum credits/backends/pricing, Quantum Inspire Tuna-17 access/gate restrictions, AWS Braket device regions and research-credit eligibility, Azure free-trial restrictions, D-Wave LaunchPad/Voyager application requirements, ACCESS affiliation policy, IonQ Research Credits, and the IBM account budget ledger. Re-check provider terms and live account balances before every hardware submission; access plans, credits, target availability, and prices change.

This project should pursue every legitimate no-cost or sponsored route to real QPU time. A free developer account is not necessarily free hardware access. The system must distinguish physical QPU execution from simulators and must never submit a job to a billable target unless the user has explicitly approved that cost.

## Provider matrix

| Provider / program | Free physical QPU? | Eligibility / status | Practical route |
|---|---|---|---|
| **Open Quantum (Quantum Rings)** | **Yes: $50 free Spark credits for new accounts, refreshed every 90 days; no credit card required** | Individual signup; no institution or vendor accounts required. Spark credits expire after 90 days and are accepted only on Public Compute. Public Compute consumes Spark first and then Full credits, so an account holding purchased Full credits could incur charges after Spark is exhausted. The portal also advertises optional Auto Refill; verify it is off before any job, and do not enable it. Providers include IonQ, Rigetti, IQM, and AQT. OpenQASM 2/3 is accepted by gate-based targets; result strings use Qiskit-style little-endian ordering (classical bit 0 rightmost). Verify the live physical target, balance, quote, and bit ordering with an asymmetric state. No region is specified in the offer. Public Compute is shared, advertises about half retail price, and public jobs contribute aggregated/anonymized data; do not submit confidential circuits or private data. | **Best verified individual alternative.** Use the quote/prepare stage, explicitly Public Compute + Standard priority, set `auto_approve_quote=False` (SDK default is `True`), and proceed only if the quote is fully covered by Spark credits. Never approve a quote that could consume Full credits; do not buy Full credits or allow paid fallback. SDK/OpenQASM; Client ID + Secret. |
| **IQM Resonance Starter** | **Yes: free physical-QPU access is advertised, up to 30 credits/month and up to 1 hour, based on availability** | Free individual signup; no academic affiliation stated. Starter includes access to selected/latest IQM QPUs and experimental QPUs, but the exact device list and usable balance depend on live availability. The pricing page lists paid Pay-as-you-go from $0.30 per QPU-second. Monthly rollover/expiry and credit-to-runtime conversion are not specified on the public page; verify the portal balance and selected device before any run. The physical location/region depends on the chosen QPU and is not specified as a universal Starter region. | Create an IQM Resonance account; verify plan says Starter and shows free credits; generate a personal API token in the dashboard (shown once; regenerating invalidates the old token). Store it only as GitHub secret IQM_TOKEN. Use iqm-client[qiskit] with IQMProvider(server_url="https://resonance.iqm.tech", quantum_computer="<live-device-name>", token=...). The documented example uses garnet for real hardware and garnet:mock for its simulator. The server URL and device name are code configuration, not assumed environment-variable names. Use shared on-demand queue, not a paid reserved timeslot. No account, token, free balance, target, or billing state is verified for this user; no automatic dispatch. |
| **Quantum Inspire / QuTech** | **Hardware access is included with a free account; zero-cost physical-QPU execution is not unambiguously promised by the current terms** | Current site lists real Tuna-5 (5-qubit), Tuna-9 (9-qubit), and Tuna-17 (17-qubit, 24 tunable couplers) superconducting transmon QPUs. Individual registration is available, but the terms say account creation is subject to approval by an authorized QuTech person; immediate self-service approval is not guaranteed. Registered users can access hardware backends and simulators; actual QPU availability is shared and queued. No numeric per-user shot quota is published: the maximum shot count is limited by data-acquisition memory, and operation limits depend on coherence and the selected backend. Tuna hardware supports mid-circuit measurement but does not support native Toffoli or binary-controlled feed-forward gates; cQASM binary-controlled gates are documented for the QX emulator only. QuTech/TU Delft is Netherlands-based, but the physical region of each hosted backend is not specified in the current public terms. The terms explicitly guarantee free simulation up to 26 qubits, but do not explicitly say that every physical QPU execution is free; advanced requests may incur costs. Non-commercial/scientific use only. Uploaded code/data are open for QuTech's own/public use and may be disseminated under open-content terms. | Register at Quantum Inspire and await account approval; confirm the account can select a live Tuna backend. Before any physical job, obtain written confirmation from support that the intended QPU usage is zero-cost for this account, and confirm current shot/time limits and any cost triggers. QASM/cQASM and SDK integrations for Qiskit/PennyLane are available. Do not upload confidential data/code. No hardware dispatch until zero-cost treatment and quotas are confirmed. |
| **IBM Quantum Open Plan** | **Yes: up to 10 minutes (10 RUs for standard QPU jobs) per 28-day rolling window** | Free individual access; Open Plan instances are created in `us-east`; Open Plan supports job/batch modes, not sessions. IBM's November 2026 changelog says `ibm_kingston` is available to all Open Plan users. A one-time 180-minute promotion is conditional and must be verified in the live account. The last owner-verified dashboard snapshot (2026-11-30 02:51:38 UTC) showed 10.00 RUs allocated, 5.98 used, 4.02 remaining (about 241 seconds), 69 workloads and 0 pending. That snapshot is now older than the repository's 24-hour verification limit. | Qiskit Runtime API key + Open Plan instance name/CRN in GitHub secrets. The repo reserves the full 600-second cap, allows one run per rolling 28 days, five jobs/107,520 shots, and keeps dispatch disabled because the last verified balance was below the full reservation and is now stale. A fresh owner dashboard check is required before any future authorization. Never fall back to a paid instance. |
| **IBM Quantum Credits** | Yes, if awarded | Institutional program; application must be led by a faculty member or research lead at an eligible institution. Utility-scale (>~30 qubits) research, typically 5–10 hours. | Only if an eligible PI/research institution is available. |
| **IonQ Quantum Cloud** | No general free-QPU entitlement with ordinary signup | Research Credits offer up to $10,000 per accepted proposal. The public call and FAQ specify a verifiable graduate student or faculty member at an accredited academic institution in a supported country; undergraduates cannot apply directly. The linked application form's opening text is broader (researchers/teachers from government research or accredited academic institutions), so treat the FAQ's stricter academic criterion as controlling and seek written clarification before relying on the broader form wording. The application requests institutional profile/role verification, project goals/approach/timeline, a resource estimate, publication intent, and consent for IonQ/partners to use project details in marketing, plus program/access terms. Applications are rolling and typically reviewed within three business days. Credits must be redeemed within 60 days and used within 12 months; they are restricted to IonQ hardware and the approved project. An IonQ account is not required to apply. | Apply only if academic eligibility can be independently verified and the project has a specific research plan/resource estimate. Review the marketing-use consent and access terms before submitting; clarify the application-form eligibility discrepancy with IonQ if relevant. No affiliation, account, or eligibility is assumed for this user. |
| **D-Wave Leap self-signup** | Limited physical-QPU demos; no general custom-job entitlement | Public Trial/Developer plan documentation and Leap API release notes distinguish demo access from custom solver submissions: trial/developer users do not receive API tokens for arbitrary solver submissions. A one-minute/month demo allowance is mentioned in support material, but the current public API documentation does not define a general custom-job quota. D-Wave systems are quantum annealers (and hybrid solvers), not gate-model processors for Shor's algorithm. | Use official demos only unless D-Wave grants a separate accepted LaunchPad or Voyager entitlement. Do not build an automatic custom solver adapter from a Trial/Developer account. |
| **D-Wave Quantum LaunchPad** | Yes, for accepted applicants | Current official D-Wave developer page confirms a **three-month free trial** for qualified applicants, including access to D-Wave annealing QPUs and hybrid solvers. It remains an exclusive, application-based program; not all submissions are accepted. It asks for professional/educational contact, organization/role, research focus and project goals. The public offer does not specify a solver-minute/task quota or guarantee a particular amount of QPU execution, so three months must not be interpreted as unlimited hardware time. | Apply only with a scientifically justified annealing/hybrid optimization experiment. Obtain written custom API permission, solver/QPU quota, exact included targets and any post-trial billing behavior before designing dispatch. It is not a Shor implementation. |
| **D-Wave Voyager** | Yes, for accepted academic groups/events | Current official page limits the program to academic courses, hackathons and hands-on workshops; it is not the route for individual exploration. It requires a professional/educational organization email, organization details, participant count, requested duration and start date; the page asks applicants to allow one month for review/implementation. Acceptance is not guaranteed. | Requires a qualifying course/workshop/hackathon organizer and group. Not a personal account entitlement. |
| **Amazon Braket** | No general Free Tier QPU entitlement | Local simulator is free; AWS Free Tier advertises one hour/month of managed simulator use for the first 12 months, not physical QPU hardware. Current QPU device regions are `us-east-1` (IonQ Forte/Forte-Enterprise and QuEra Aquila), `us-west-1` (Rigetti Ankaa-3 and Cepheus-1-108Q), and `eu-north-1` (AQT IBEX-Q1, IQM Garnet/Emerald). QuEra Aquila is an analog neutral-atom Hamiltonian-simulation device, not a gate-model Shor target. Braket service endpoints also include `us-west-2` and `eu-west-2`, but the current listed QPU devices are not in those regions. **`us-east-2` (Ohio), the user's existing AWS region, is not a supported Braket region**, explaining why the console may say the service is unsupported there. Current QPU pricing is $0.30/task plus per-shot fees ranging from $0.000425 (Rigetti) to $0.08 (IonQ); IonQ error-mitigation tasks have a 2,500-shot minimum. Braket Direct reservations are $2,500–$7,000/hour depending on QPU. S3, notebooks/EC2, hybrid jobs and other infrastructure can be billed separately. Braket per-device spending limits apply only to on-demand/hybrid QPU tasks and exclude simulators, notebooks, hybrid-job EC2 and Braket Direct reservations. | QPU only with an awarded research credit or explicit spend approval. AWS Cloud Credit for Research is open to full-time faculty, full-time research staff and enrolled graduate/postgraduate/PhD students at accredited research institutions; student awards are capped at $5,000, faculty/staff awards are uncapped, and typical review is 90–120 days. No account credit is assumed to cover QPU tasks. Do not change the user's region or billing settings; no dispatch without a confirmed credit balance and cost ceiling. |
| **Azure Quantum** | No currently verified individual QPU credit entitlement; simulators are free, hardware is billable | Microsoft's current troubleshooting documentation explicitly says credits from the 30-day free Azure trial subscription are **not eligible** for quantum hardware providers. The old $500 first-workspace credit is not a verified current QPU entitlement. Provider targets vary by region and subscription; Azure storage/infrastructure is billed separately. Current IonQ Azure PAYG lists minimums of $97.50 for Aria 1 and $168.195 for Forte 1 with default error mitigation (lower if mitigation is disabled), before infrastructure. | Treat Azure free-trial credits as simulator/infrastructure credits only, not QPU funding. Hardware requires a provider-specific award, research credit or approved paid subscription. Verify target, region, pricing and storage costs; do not create paid resources or submit a job from this project. |
| **Azure Quantum research credits** | No general individual QPU award currently verified | No current official public offer guaranteeing free individual QPU execution was confirmed in this recheck. Treat any provider- or institution-specific research award as conditional and require an award letter naming the covered target, amount, expiry and billing scope. | Do not budget or dispatch against an assumed $10,000 credit. Verify a live workspace balance and hardware eligibility directly with Microsoft/provider before any use. |
| **AQT Testbed** | No-cost physical QPU access for accepted external research collaborations; no current open annual call | The current User Program page says the program is being restructured and will not issue its usual annual open call. Non-proprietary work intended for publication; academia, industry, and government collaborations. An older proposal-guide page still describes an annual open call, so the current User Program page takes precedence until AQT confirms otherwise. | Email aqt@lbl.gov or use the current collaboration form to ask whether a project can be considered; acceptance and timing are not guaranteed. |
| **CloudBank / ACCESS / NAIRR Pilot** | Potentially, through an awarded cloud allocation; not a blanket free-QPU entitlement | CloudBank says U.S.-based researchers and educators can request cloud allocations through ACCESS; however, the current ACCESS policy requires every PI and user to be affiliated with an eligible organization and use a matching organizational email. Unaffiliated/self-employed individuals cannot lead or participate in an ACCESS allocation. CloudBank community requests require an eligible PI at a U.S. academic/nonprofit research institution, federal/state agency or FFRDC. Allocations are awards, not cash or a QPU-specific credit balance; QPU task/shot charges and cloud infrastructure must fit the approved budget. | Requires a genuine eligible U.S. institutional affiliation and PI. Submit a project description and complete cloud cost estimate through ACCESS/CloudBank; verify the award explicitly covers the selected quantum provider and related storage/compute before any hardware use. NAIRR Pilot is a separate route and is not a general individual QPU grant. |
| **Haiqu Academic Program** | Free SDK/platform access is application-based; free physical-QPU credits are not confirmed | Application asks for institution/research group, role, and research area. The platform advertises access to IBM, IonQ, IQM, Rigetti, and OQC QPUs plus budget estimation/control, but it does not state that underlying provider QPU charges are waived. AWS compute support requires an approximately 300-word project proposal and budget estimate; credits pass through several approval levels and are not guaranteed. | Apply for free platform access only if the institution/research-group requirement can be truthfully met. Treat every QPU quote as billable unless a written credit award covers it; do not dispatch on SDK access alone. |
| **Google Quantum AI / Willow Early Access** | Yes, selected research partners only | Proposal-based cohort with institutional/employer eligibility and a dedicated research-group member. May 15, 2026 deadline passed; decisions have been notified. Google QCS hardware is restricted to approved groups/sponsors. | Monitor future calls; not a current individual route. |
| **NERSC QCAN — IBM QIC** | Yes, selected projects; 2026 cycle now treated as closed | The 2026 call offered up to 6 months and typically up to 60 minutes/28 days, with institutional agreement and DOE-aligned published research. The 2026 allocation period has elapsed; no residual availability or next-cycle call is verified. | Monitor the next QCAN call; do not assume a 2026 application can still be accepted. Requires a legitimate institution and approved project. |
| **NERSC QCAN — QuEra Aquila/Gemini** | Yes, selected Aquila projects; Gemini Stage B | 2026 call closed February 28. Aquila awards up to 12.5 hours Stage A and 25 Stage B; Gemini Stage A was simulation-only and up to 10 Stage B hours. Projects must be open research and align with DOE mission; project period ends 2026. | Closed; monitor the next call. |
| **Sandia QSCOUT** | Historically yes, approved non-proprietary projects | No-fee user projects were available worldwide. DOE funding redirection announced discontinuation by end of FY2026; as of Nov 19 the announced period has passed and this is not a current open program. | Email qscout@sandia.gov only to verify whether the program is closed or any short project remains possible. |
| **Rigetti / Quantinuum direct or Azure** | No verified general free-QPU account | Hardware is pay-as-you-go or subscription unless credits/awards cover it; simulators are free. Azure provider billing and regional eligibility apply. | Simulator first; hardware only with confirmed credits or approved funding. |

## Time-limited no-cost IQM hardware opportunity (checked 27 November 2026)

IQM's official **Quantum Error Correction School** is scheduled for **15–17 December 2026**. It is advertised as free, fully online, and includes hands-on labs on real IQM hardware. Registration creates a free IQM Resonance account; the only stated lab requirement is an IQM Resonance account. The 16 December hardware lab includes a real quantum-memory experiment, and the 17 December session compares codes on real hardware and covers pulse-level optimization. There is no academic-affiliation requirement stated on the event page.

- Registration: https://schools.iqmacademy.com/
- Official IQM Resonance Starter pricing: https://iqm.tech/products/iqm-resonance/
- December 16 hardware lab: 10:00–13:00 CET or 18:00–21:00 CET. For Pacific Standard Time, these correspond to 01:00–04:00 or 09:00–12:00 PST.
- December 15 and 17 sessions have the same two time windows.
- Attend at least two days live to receive the advertised certificate; recordings and labs are also shared afterwards.

**Project value:** this is a near-term route to learn and execute genuine quantum-memory/QEC experiments on physical superconducting QPUs, rather than just run a simulator. It is not a route to execute Shor or a Bitcoin-key search. The event page does not identify the exact QPU model, per-attendee shot quota, or how event lab use interacts with the monthly Starter credit balance. Confirm those details in the event instructions/Resonance dashboard; do not switch to Pay-as-you-go, reserve a paid timeslot, or incur a charge. No account has been created and no event registration or hardware job has been performed by this project.

## Current priorities

1. **IQM Resonance Starter:** strongest newly verified direct free-QPU route to check first. The official page advertises up to 30 credits/month and up to one hour on selected QPUs, based on availability. The public page does not explain credit rollover or exact conversion to QPU seconds, so check the live Starter balance, target and usage estimate. Stay on Starter and the shared on-demand queue; do not select Pay-as-you-go (from $0.30/QPU-second) or reserve a paid timeslot. A real backend such as garnet is distinct from garnet:mock.
2. **Open Quantum:** $50 free Public Compute credit every 90 days, no card required, available on physical Rigetti/IonQ/IQM/AQT targets. Current Public Rigetti Cepheus-1-108Q pricing is $0.18/task plus $0.000255/shot. The 5-repetition Bell workload (21 circuits × 1,024 shots) is 105 tasks and 107,520 shots; assuming one task per circuit, the estimate is $46.3176, leaving only $3.6824 of the $50 credit. This is a price-list estimate, not a live quote. Use quote/prepare only, auto_approve_quote=False, Public Compute + Standard priority, Auto Refill off, and no purchased Full credits or paid fallback. The Open Quantum MCP spend policy also documents a default 10-Spark-credit hard cap; the full workload estimate is about 23.16 credits and would be rejected by that MCP guard. Do not raise the cap. A one-repetition 21-circuit/1,024-shot smoke test is about $9.26 (4.63 credits) under the published rates, but one repetition is not sufficient for the planned hierarchical bootstrap or a robust multi-repetition estimate.
3. **IBM Quantum Open Plan:** free individual access, up to 10 minutes/10 RUs per 28-day rolling window; ibm_kingston is listed for Open Plan. The repository's 600-second budget guard remains disabled pending a fresh dashboard check. Prior IAM authentication passed but instance access returned HTTP 403 / Cloudflare 1010; no retry or job has been submitted.
4. **Quantum Inspire:** free individual account registration and access to real Tuna-5/9/17 hardware are advertised, but the current terms explicitly guarantee free simulation, not unambiguous zero-cost physical-QPU use. Ask support to confirm no-cost QPU execution and limits before submitting. Tuna hardware allows mid-circuit measurement but not binary-controlled feed-forward; that cQASM feature is QX-emulator-only, so our split-address measurement cleanup cannot be run directly on Tuna without a supported alternative. A coherent phase-oracle surrogate, Bell/GHZ, and small stabilizer circuits are viable hardware candidates after authorization. The platform's data terms allow uploaded algorithms/data to be reused and disseminated by QuTech.
5. **Azure Quantum credits:** possible but account-specific; verify the live credit balance, supported provider/region, expiry and storage/infrastructure charges.
6. **D-Wave LaunchPad:** possible application for a scientifically justified annealing/hybrid optimization task, not Shor.
7. **IonQ Research Credits / CloudBank / ACCESS / NERSC / AQT:** pursue only through truthful institutional or approved research routes. No award or affiliation is assumed.
8. **Haiqu / Google Early Access / IBM Quantum Credits:** institution- or cohort-dependent; no general free individual QPU entitlement verified.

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
- Azure current provider pricing (last updated 2026-11-02): https://learn.microsoft.com/en-us/azure/quantum/pricing
- Azure provider pricing: https://learn.microsoft.com/en-us/azure/quantum/pricing
- Azure Quantum credit FAQ: https://learn.microsoft.com/en-us/azure/quantum/credits-faq
- Open Quantum platform: https://www.openquantum.com/about
- Open Quantum product/credit page: https://www.quantumrings.com/openquantum
- Open Quantum SDK docs: https://docs.openquantum.com/
- Open Quantum credits/pricing: https://docs.openquantum.com/concepts/credits/
- Open Quantum SDK authentication: https://docs.openquantum.com/core-sdk/authentication/
- Open Quantum SDK keys: https://docs.openquantum.com/portal/sdk-keys/
- Open Quantum job submission: https://docs.openquantum.com/core-sdk/job-submission/
- Open Quantum backend discovery: https://docs.openquantum.com/core-sdk/backend-discovery/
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


- IQM Resonance pricing and Starter tier: https://iqm.tech/products/iqm-resonance/
- IQM Qiskit integration, token setup, and real-vs-mock backend distinction: https://docs.iqm.tech/iqm-client/user_guide_qiskit.html
- IQM client integration/authentication: https://docs.iqm.tech/iqm-client/integration_guide.html
- IQM Qrisp integration: https://docs.iqm.tech/iqm-client/user_guide_qrisp/index.html
- Quantum Inspire current hardware backends: https://www.quantum-inspire.com/backends/
- Quantum Inspire Tuna processor specifications: https://www.quantum-inspire.com/kbase/tuna-operational-specifics/
- Quantum Inspire free account and backend access: https://www.quantum-inspire.com/kbase/managing-your-account/
- Quantum Inspire current general conditions of use: https://www.quantum-inspire.com/terms-and-conditions/
- Quantum Inspire Tuna backend gate set, mid-circuit measurement and Toffoli restrictions: https://www.quantum-inspire.com/kbase/tuna-operational-specifics/
- Quantum Inspire binary-controlled gates are QX-emulator-only: https://www.quantum-inspire.com/kbase/cqasm-binary-controlled-gates/
- Quantum Inspire hardware shot limits (DAQ-memory bound, no numeric cap published): https://www.quantum-inspire.com/kbase/hardware-backends/
- Quantum Inspire SDK/Qiskit/PennyLane integration: https://www.quantum-inspire.com/kbase/software-development-kit
- Open Quantum current Public Compute prices and $50/90-day offer: https://www.openquantum.com/pricing
- Open Quantum current physical-provider list: https://www.openquantum.com/providers
- Open Quantum MCP default 10-credit spend cap and explicit confirmation behavior: https://docs.openquantum.com/mcp/tools/
- Open Quantum Spark/Full credit consumption and exact quote behavior: https://docs.openquantum.com/concepts/credits/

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

## New access route: Open Quantum Public Compute (checked 22 Nov 2026)

Official Open Quantum/Quantum Rings documentation advertises **$50 of free quantum compute credits claimable every 90 days**, with no credit card required. The Public Compute network exposes physical QPUs from IonQ, Rigetti, IQM, and AQT through a single SDK/web portal; Public Compute is advertised as half the cost of Private Compute. This is a vendor/platform offer and must be verified in the user's live account before any job.

**Practical account verification:**

1. Create a free account at https://www.openquantum.com/ and claim the $50 Spark credits in the dashboard. Spark credits expire after 90 days and are valid only on Public Compute.
2. Confirm the Spark balance and expiry, and that the selected target is a **physical QPU** rather than a simulator.
3. Use live backend discovery to select an online QPU. Open the job-preparation quote for a small Bell circuit; check the exact credit cost before submitting.
4. Safeguards: explicitly choose Public Compute + Standard priority, set `auto_approve_quote=False` (the SDK default is `True`), and abort if the quote exceeds remaining Spark credits. Do not buy Full credits; Public Compute can consume purchased Full credits after Spark if present, so verify the account has no Full-credit balance. No paid fallback.
5. Create an SDK key in the portal; the Client Secret is displayed once at creation and each account can hold up to two keys. Store only in secure secrets (suggested GitHub names `OPENQUANTUM_CLIENT_ID`, `OPENQUANTUM_CLIENT_SECRET`); never paste credentials into chat or commit them. The SDK can read these environment variables.
6. First experiment should be the portable Bell QASM suite at 256–512 shots/circuit, then normalize the raw counts and uncertainty. No cryptographic circuit.

The access route is **not yet cleared for project dispatch**: no user account, claimed Spark credits, credentials, live target status, cost preview, or account credit configuration has been verified. Do not create an automatic workflow or submit a job until these are confirmed.


### Open Quantum format and result-order verification

Official documentation checked 2026-11-22:

- [Input formats](https://docs.openquantum.com/concepts/input-formats/) confirms OpenQASM 2 and 3 are supported on gate-based hardware.
- [Cirq supported operations](https://docs.openquantum.com/cirq-plugin/supported-operations/) states platform bitstrings use little-endian order with classical bit 0 at the rightmost character and recommends verifying with an asymmetric state on each new backend.
- The portable adapter now preserves raw provider counts, classical-bit-to-qubit mapping, and order metadata, and emits a second logical-qubit-ascending count map. This transformation is not hardware validation; the backend's actual ordering still must be confirmed.


## Open Quantum pricing detail (checked 24 Nov 2026)

The current official pricing page and credits documentation still advertise 25 Spark credits (USD $50 equivalent) every 90 days for free accounts. Spark credits expire after 90 days and are accepted only for Public Compute. Full credits are purchased and can be used on Public or Private Compute; verify the account has no Full-credit balance before submitting because a job can consume Full credits after Spark credits.

The pricing page currently lists these illustrative Public Compute rates (USD equivalent; always use the live job quote before submission):

| Physical backend family | Public task fee | Public per-shot fee | Private task fee | Private per-shot fee |
|---|---:|---:|---:|---:|
| AQT IBEX Q1 | $0.18 | $0.0141 | $0.36 | $0.0282 |
| IonQ Forte / Forte-1 | $0.18 | $0.048 | $0.36 | $0.096 |
| IQM Emerald | $0.18 | $0.00096 | $0.36 | $0.00192 |
| Rigetti Cepheus-1-108Q | $0.18 | $0.000255 | $0.36 | $0.00051 |

These are provider/platform price-list examples, not a verified balance or entitlement for this account. The free $50 is finite and may cover only a limited number of shots depending on backend. Continue to require Public Compute, Standard priority, auto_approve_quote=False, a live quote fully covered by Spark credits, and no paid Full-credit fallback. The user's Open Quantum account, live target, credits, and quote remain unverified; no job was submitted.

Official sources:
- https://www.openquantum.com/pricing
- https://docs.openquantum.com/concepts/credits/


## Open Quantum billing-control recheck (25 Nov 2026)

The current official SDK reference confirms three defaults that matter for a no-spend experiment:

- `execution_plan="auto"` selects the cheapest available plan rather than guaranteeing Public Compute.
- `queue_priority="auto"` selects the cheapest priority rather than explicitly fixing Standard.
- `auto_approve_quote=True` is the default, so a job quote is automatically approved unless the caller overrides it.

For this project, any future user-authorized adapter must explicitly set `execution_plan="public"`, `queue_priority="standard"`, and `auto_approve_quote=False`. A prepare/quote stage must be inspected before job creation. The backend metadata must report `type="QPU"` (not Simulator) and `accepting_jobs=true`.

Public Compute accepts both Spark and Full credits. The platform consumes Spark credits first, then purchased Full credits. Therefore, a zero-cost guard cannot rely only on having Spark credits: the user's account must also have no Full-credit balance available for fallback, and the exact quote must fit within the remaining Spark balance. This project has not inspected the user's account or credit balance and has not submitted an Open Quantum job.

Official sources checked:
- [SDK job submission defaults and quote behavior](https://docs.openquantum.com/core-sdk/job-submission/)
- [Backend QPU vs simulator metadata](https://docs.openquantum.com/concepts/backends/)
- [Spark/Full credit order and Public Compute eligibility](https://docs.openquantum.com/concepts/credits/)
- [Open Quantum current public/private pricing and Auto Refill disclosure](https://www.openquantum.com/pricing)
- [IonQ Research Credits call, eligibility, and expiry](https://www.ionq.com/programs/research-credits/call-for-proposals)
- [Amazon Braket current QPU task and per-shot pricing](https://aws.amazon.com/braket/pricing/)

- IBM Resource Units, Open Plan region and mode restrictions: https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview and https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/run-jobs-session
- IBM November 2026 QPU access changelog (`ibm_kingston`, 180-minute promotion, RU model): https://quantum.cloud.ibm.com/docs/en/guides/changelog-quantum-compute-service


## 26 November 2026 official-source recheck: Open Quantum, IBM and IonQ

The official Open Quantum pages were rechecked on 26 November. They still document **individual free-account access to real QPUs**, not just simulators: new accounts receive 25 Spark credits ($50 equivalent) every 90 days, with no credit card required. Spark expires 90 days after grant and is accepted only on Public Compute. Current official backend documentation distinguishes physical targets with `type="QPU"` from simulators; the public backend list includes IonQ Forte-1, Rigetti Cepheus-1, IQM Emerald/Garnet, and AQT IBEX-Q1. A live target must still be checked for `status="Online"` and `accepting_jobs=true` before any submission.

### Exact account and secret setup

1. Create an individual account at [Open Quantum](https://www.openquantum.com/) and claim the 25 Spark credits. No academic affiliation is stated as a requirement for this signup offer.
2. In the portal, open **SDK Keys** and create a key. Keep the secret out of chat and source control. The documented SDK authentication variables are `OPENQUANTUM_CLIENT_ID` and `OPENQUANTUM_CLIENT_SECRET` (the client ID begins with `s_`). The alternative is an SDK-key JSON file referenced by `OPENQUANTUM_SDK_KEY`.
3. If the user wants repository-side quote checks later, store the two values as GitHub Actions secrets with the exact names `OPENQUANTUM_CLIENT_ID` and `OPENQUANTUM_CLIENT_SECRET`. Do not paste them into a prompt, issue, workflow file, or committed `.env`.
4. Before any job, inspect the account's Spark balance and expiry, confirm there are **no purchased Full credits available for fallback**, and ensure optional Auto Refill is off.
5. Discover the target and verify that its metadata says physical `QPU`, not `Simulator`, with `Online` status and `accepting_jobs=true`.
6. Prepare a quote without submitting. Explicitly choose `execution_plan="public"`, `queue_priority="standard"`, and `auto_approve_quote=False`. Proceed only if the exact quote is fully covered by remaining Spark credits. Priority/Instant queues cost more; Public Compute is shared and its routing is anonymized.
7. Do not add automatic dispatch until the account, credentials, Spark balance/expiry, Full-credit fallback state, live QPU target, quote, and billing controls have all been independently verified.

**Current project status:** this is the strongest verified additional individual free-QPU route. The user's Open Quantum account, SDK credentials, credit balance, target authorization, and live quote remain unverified. No account was accessed and no Open Quantum job was submitted. The repository's Open Quantum adapter remains result-normalization only; it is not an automatic hardware submitter.

### IBM and IonQ confirmation

IBM's official Open Plan documentation continues to state up to 10 minutes (10 RUs for standard QPU jobs) per 28-day rolling window, with Open Plan instances in `us-east`. The one-time 180-minute promotion requires a non-trial account, at least 20 minutes of use during a 12-month period, and opting in; this account's eligibility and remaining runtime remain unverified. No paid fallback is permitted.

IonQ's current Research Credits page still offers up to $10,000 per accepted proposal, but the applicant must be a verifiable graduate student or faculty member at an accredited institution in a country served by IonQ or its cloud partners. This is not a general free individual signup entitlement. No eligibility is assumed.

Official sources:
- [Open Quantum free-account onboarding](https://docs.openquantum.com/)
- [Open Quantum credits and 90-day expiry](https://docs.openquantum.com/concepts/credits/)
- [Open Quantum physical QPU backend metadata](https://docs.openquantum.com/concepts/backends/)
- [Open Quantum SDK authentication](https://docs.openquantum.com/mcp/installation/)
- [Open Quantum quote and spend safeguards](https://docs.openquantum.com/mcp/tools/)
- [Open Quantum Public Compute pricing and free Spark credits](https://www.openquantum.com/pricing)
- [IBM Open Plan quota and region](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview)
- [IonQ Research Credits eligibility](https://www.ionq.com/programs/research-credits/call-for-proposals)


## 26 November 2026 CloudBank and AQT official-source recheck

CloudBank's current guidance says U.S.-based researchers and educators can request resources through ACCESS and the NAIRR Pilot for AI-specific resources. The current ACCESS allocations policy adds an important restriction: every PI and user must be affiliated with an eligible organization and use an organizational email matching that affiliation; unaffiliated/self-employed individuals are not eligible to lead or participate. For an eligible institutional research route, the ACCESS guide requires a cloud cost estimate, allocation type, CV/resume (up to three pages) for the PI and co-leads, and grant information if available. Listed allocation tiers are Explore (up to $10,000/year), Discover ($37,500/year), and Accelerate/Maximize ($75,000/year). These are allocation ceilings, not guaranteed cash or a QPU-specific credit balance. Amazon Braket still bills QPU tasks and shots separately, and S3/other AWS infrastructure may add charges; only an approved allocation that explicitly covers the complete estimate could safely sponsor a QPU experiment.

AQT's current main User Program page says the program is being restructured and will not issue its usual annual open call, while an older proposal-guide page still describes an annual call. Treat the current main page as controlling: contact AQT directly about possible collaboration, and do not assume an open application window. AQT says external research collaborations are provided at no additional cost when they are non-proprietary and intended for publication; eligibility, project fit, and acceptance remain at AQT's discretion.

Official sources checked:
- [CloudBank availability through ACCESS and NAIRR Pilot](https://www.cloudbank.org/news/cloudbank-now-available-through-access-and-nairr-pilot)
- [CloudBank request access](https://www.cloudbank.org/request-access-commercial-cloud-resources)
- [ACCESS CloudBank research prerequisites and allocation tiers](https://www.cloudbank.org/training/access-cloudbank-research)
- [AQT current User Program status](https://aqt.lbl.gov/about-aqt/collaborate-with-us/)
- [AQT older proposal guide (conflicting annual-call wording)](https://aqt.lbl.gov/about-aqt/collaborate-with-us/user-letter-of-intent-and-proposal-guide/)
- [Amazon Braket current QPU and infrastructure pricing](https://aws.amazon.com/braket/pricing/)


## IBM budget authorization isolation (26 November 2026)

A workflow-log review found that unit tests reserving against temporary fixture ledgers were writing `IQP_BUDGET_RESERVED` into GitHub Actions' `GITHUB_ENV`. Although no QPU step ran in the offline test workflow, that synthetic flag could have appeared in later steps. The guard now exports the authorization variables only when the reservation uses the repository's actual default shared ledger and the process is running in GitHub Actions. Regression tests cover both the isolated temporary-ledger case and the intended default-ledger case. The real ledger remains disabled with zero verified runtime and no reservations.


### Additional provider-source recheck (26 November 2026)

D-Wave's current LaunchPad page advertises a three-month trial with access to real quantum computers, but it is application/acceptance based. D-Wave's Leap API release notes explicitly state that generic Trial and Developer plans cannot use API tokens for arbitrary solver submissions; they can run only selected demos and view statistics. Thus a free account or old trial label is not enough to authorize custom QPU jobs. Voyager remains a separate, accepted cohort route for academic courses, hackathons, and workshops, requiring an organization email and an application.

Haiqu's Academic Program currently advertises free SDK/platform access and direct backend connections to several real QPU providers, but the page does not promise free QPU execution. Its AWS compute support requires an AWS account, roughly 300-word project proposal, and resource budget; credits are subject to multiple approval levels and are not guaranteed. The application asks for institution/research-group information. It is a promising software/collaboration route, but no hardware-credit award or billing waiver is verified.

Official sources:
- [D-Wave LaunchPad three-month trial](https://www.dwavequantum.com/quantum-launchpad/)
- [D-Wave Leap API trial/developer restrictions](https://docs.dwavequantum.com/projects/leap_sapi/en/latest/release_notes.html)
- [D-Wave Voyager program](https://www.dwavequantum.com/quantum-voyager/)
- [Haiqu Academic Program and free platform application](https://www.haiqu.ai/academic)


## Open Quantum free-credit budget estimate (26 November 2026)

The current official price page lists Public Compute task fees of $0.18 and per-shot prices (USD equivalent) of $0.000255 for Rigetti Cepheus-1-108Q, $0.00087 for IQM Garnet, $0.00096 for IQM Emerald, $0.0141 for AQT IBEX Q1, and $0.048 for IonQ Forte-1/Forte Enterprise. New accounts receive $50 Spark credits every 90 days, no credit card is required, and Spark is valid only on Public Compute. Public jobs contribute aggregated/anonymized data, so treat this as a non-private research environment.

For a planning example, the portable Bell suite has 21 circuits. At 256 shots/circuit (5,376 shots total), assuming one billable task per circuit, the price-list arithmetic is:

| Public backend | Task component | Shot component | Estimated total |
|---|---:|---:|---:|
| Rigetti Cepheus-1-108Q | $3.78 | $1.37 | **$5.15** |
| IQM Garnet | $3.78 | $4.68 | **$8.46** |
| IQM Emerald | $3.78 | $5.16 | **$8.94** |
| AQT IBEX Q1 | $3.78 | $75.80 | **$79.58** |
| IonQ Forte-1 | $3.78 | $258.05 | **$261.83** |

If the provider accepts multiple circuits in one task, the task component may be lower; the per-shot component is unchanged. These are estimates from the public price list, not quotes or an entitlement. The exact prepared-job quote is authoritative. On this price list, Rigetti or IQM appears to be the most plausible first use of the $50 Spark credit for a 21-circuit Bell experiment; AQT and IonQ do not fit this example's $50 budget. Do not infer that a QPU is currently online from the static backend list—query live status and `accepting_jobs`.

For any actual submission, still require: no purchased Full-credit balance, Auto Refill disabled, Public Compute + Standard priority, `auto_approve_quote=False`, physical `type="QPU"`, live Online/accepting status, and an exact quote fully covered by remaining Spark credits. No account, balance, live quote, or target status has been verified for this project, and no job has been submitted.

The same conservative hardware workload configured for the IBM workflow—**5 repetitions × 21 circuits × 1,024 shots = 105 tasks (if one task per circuit per repetition) and 107,520 shots**—has this list-price estimate:

| Public backend | 105 task fees | 107,520 shot fees | Estimated total |
|---|---:|---:|---:|
| Rigetti Cepheus-1-108Q | $18.90 | $27.42 | **$46.32** |
| IQM Garnet | $18.90 | $93.54 | **$112.44** |
| IQM Emerald | $18.90 | $103.22 | **$122.12** |
| AQT IBEX Q1 | $18.90 | $1,516.03 | **$1,534.93** |
| IonQ Forte-1 | $18.90 | $5,160.96 | **$5,179.86** |

At the published rates, Rigetti is the only listed backend that appears to fit this full 5×1,024-shot experiment inside the $50 Spark allowance, with only about $3.68 of headroom. This is a **price-list calculation, not a quote or an entitlement**; batching, platform changes, backend status, task interpretation, and any additional charges can change the result. A prepared quote below the actual Spark balance is mandatory. If the quote is above the balance, reduce shots/repetitions or abort—never fall back to Full credits or Auto Refill.


Official sources:
- [Open Quantum current Public/Private price list and $50 signup credits](https://www.openquantum.com/pricing)
- [Open Quantum credits and Spark/Full consumption order](https://docs.openquantum.com/concepts/credits/)
- [Open Quantum physical backend types and current backend list](https://docs.openquantum.com/concepts/backends/)


## Time-limited IQM hardware-credit opportunities (checked 28 November 2026)

### QuantumGrad Qiskit Fall Fest 2026 — submission deadline 29 November, 17:00 CET

[QuantumGrad's official event page](https://www.quantumgrad.com/qiskit-fall-fest-2026/hackathon) advertises a free online hackathon running 27–29 November 2026 and says signup for IQM Resonance through its Fall Fest link grants **100 complimentary IQM Resonance credits** for real-hardware runs. The event is open worldwide subject to IQM/IBM country restrictions, minimum age 16, and accepts solo participants or teams of 1–5. The published **submission deadline** is **17:00 CET on 29 November 2026** (08:00 PST); the page does not state a separate account-registration cutoff. The event page says hardware runs consume credits and credits cannot be extended. The linked IQM Resonance Fall Fest signup page explicitly displays **100.00 credits, valid for 3 months**; treat that signup-page expiry as controlling and verify the credited balance/expiry in the account before any run.

The event's hackathon rules require code written during the event window, a public repository and write-up, and disclosure of AI assistance. Existing project work should not be repackaged as newly written hackathon work. This is a community event organized by QuantumGrad, with IQM supplying credits/prizes; it is distinct from the normal Resonance Starter allowance of up to 30 credits/month. The event page says the Fall Fest account-signup link grants the 100 credits; verify the credited balance in the portal before any hardware run.

No account has been created, no registration has been submitted, no credits have been claimed, and no QPU job has been submitted by this project.

### IQM Quantum Error Correction School — 15–17 December 2026

[IQM's official school page](https://schools.iqmacademy.com/) advertises a free, fully online school with hands-on labs on real IQM hardware. The 16 December hardware lab covers quantum memory, real-time decoding, and logical gates; the 17 December session compares codes on hardware and discusses pulse-level optimization. An IQM Resonance account is required, and the school signup creates a free account. The page does not publish an event-specific QPU shot quota or guarantee a particular backend; check the account's free plan, live target, and balance before any job.

### No-spend controls

For either route, keep the account on a free plan, do not enable paid Pay-as-you-go or reserved timeslots, verify the exact credit balance and live physical QPU target, and stop if the portal shows a charge or asks for paid fallback. Credits are not interchangeable across provider accounts, and QPUs remain separate processors; results can be compared but not physically pooled.

Official references:
- [QuantumGrad Qiskit Fall Fest 2026](https://www.quantumgrad.com/qiskit-fall-fest-2026/hackathon)
- [IQM Quantum Error Correction School](https://schools.iqmacademy.com/)
- [IQM Resonance pricing and Starter plan](https://iqm.tech/products/iqm-resonance/)


### Status update — 29 November 2026

The QuantumGrad Fall Fest submission deadline of 17:00 CET on 29 November has now passed. Do not treat its 100-credit signup offer as an open new project route; no project account or credits were claimed. If a user already claimed those credits, the portal balance and expiry remain authoritative.

The IQM Quantum Error Correction School remains upcoming on 15–17 December 2026. Each day repeats the same session at 10:00–13:00 CET or 18:00–21:00 CET; for Pacific time, the latter is 09:00–12:00 PST. The 16 December session is the real-hardware memory/decoding/logical-gates lab. The school page confirms free attendance and hands-on real-hardware labs, but does not publish a per-user shot quota or promise a particular QPU model. A free IQM Resonance account is required and is created by school signup. Keep the account on a free tier and verify any account-specific balance before running anything.

Current official check: [IQM school agenda and registration](https://schools.iqmacademy.com/).


### Quote-only SDK safeguard (rechecked 1 December 2026)

The current Open Quantum API reference distinguishes a preparation quote from a submitted execution job. The high-level `submit_job()` wraps upload, preparation, quote approval, job creation, and polling; `auto_approve_quote` defaults to `True`. Do not use this high-level method for a no-spend preflight.

A safe quote-only sequence is:

1. `upload_job_input()` uploads the circuit and returns an upload ID.
2. `prepare_job()` validates the input, calculates pricing, and returns a preparation ID.
3. Poll that preparation with `get_preparation_result()` (or the `wait_for_preparation()` helper) until it is `Completed`; this only retrieves the preparation status and quote, it does **not** create or submit an execution job.
4. Inspect the returned `quote` and use `choose_plan_and_priority(..., execution_plan="public", queue_priority="standard")` to verify the intended Public + Standard selection. This selects a quote option but still does not submit.
5. Stop. **Do not call `create_job()`, `submit_job()`, or `wait_for_job()`.** The API reference states that `create_job()` deducts credits and places the job in the execution queue.

Spark credits are accepted only for Public Compute, expire after 90 days, and Public jobs consume Spark first then purchased Full credits. A price-list estimate is not an entitlement: before any future submission, the exact prepared quote and actual Spark/Full balances must be verified. Never allow a job to fall through to Full credits.

This remains documentation only. No SDK credentials, account balance, backend status, quote, or QPU submission has been verified for this project.

Official API references:
- [Open Quantum SDK lifecycle and quote controls](https://docs.openquantum.com/api-reference/)
- [Open Quantum credits, expiry, and Spark/Full consumption order](https://docs.openquantum.com/concepts/credits/)
- [Open Quantum physical backend type and live status fields](https://docs.openquantum.com/concepts/backends/)


## 1 December 2026 official-source recheck

### Confirmed individual no-cost hardware paths

- **Open Quantum:** official pricing currently advertises $50 of free Spark credits at signup and every 90 days, with no credit card required. Spark expires after 90 days and is valid only on Public Compute. Public Compute accepts Spark first and then purchased Full credits; therefore, a user account that has Full credits available can fall through to paid credits after Spark is exhausted. Before any job, verify no Full-credit fallback, Auto Refill off, live backend type `QPU`, `Online` status and `accepting_jobs=true`, exact prepared quote, and Public + Standard priority. Current official Public Compute prices include Rigetti Cepheus-1-108Q at $0.18/task + $0.000255/shot, IQM Garnet at $0.18/task + $0.00087/shot, IQM Emerald at $0.18/task + $0.00096/shot, AQT IBEX Q1 at $0.18/task + $0.0141/shot, and IonQ Forte-1 at $0.18/task + $0.048/shot. These are price-list estimates, not a live quote or a user's entitlement. Public runs are shared/anonymized; do not submit confidential data.
- **IQM Resonance Starter:** the current official page confirms a free Starter plan with up to 30 credits/month, based on availability, and up to one hour of access to current QPUs. Pay-as-you-go starts at $0.30/QPU-second; reserved/skip-the-queue access is a separate paid path. Public documentation does not specify credit rollover/expiry or a guaranteed target/quota. The December 15–17 QEC School remains a free event with advertised real-hardware labs, but no per-attendee shot quota is published.
- **IBM Open Plan:** free physical QPU access remains up to 10 RUs (about 10 minutes of standard QPU compute) per 28-day rolling window. The local guard remains disabled. The last account snapshot is 4.02 RUs remaining (about 241 seconds), below the 600-second reservation, and is now stale under the 24-hour freshness gate. Do not submit until the owner records a fresh dashboard balance.

### Important exclusions and access constraints

- **Amazon Braket:** the AWS Free Tier's one-hour/month allowance is for the managed simulator, not QPU hardware. The current QPU device list places AQT/IQM in `eu-north-1`, IonQ/QuEra in `us-east-1`, and Rigetti in `us-west-1`. `us-east-2` (Ohio) is not a supported Braket region, so the user's earlier console message is consistent with region support, not proof of a disabled account. QPU tasks are paid. AWS Cloud Credit for Research requires an eligible researcher at an accredited institution; student awards are up to $5,000, faculty/staff awards are uncapped, and typical review is 90–120 days. Braket's optional per-device spending limit does not cover notebooks, hybrid-job EC2, simulators or Braket Direct reservations.
- **Azure Quantum:** Microsoft's current troubleshooting page explicitly excludes credits from the 30-day Azure free-trial subscription from quantum hardware providers. Free simulators remain available; physical targets are provider-billed. Do not count the old $500 first-workspace promotion as QPU funding.
- **ACCESS/CloudBank:** the current ACCESS policy now explicitly bars unaffiliated/self-employed users from leading or participating in allocations and requires matching organizational email. A genuine eligible U.S. institutional PI is needed; CloudBank allocation ceilings are not a QPU-specific free balance.
- **D-Wave:** LaunchPad is still an exclusive application-based trial, but the current public page does not state its duration or solver quota. Voyager is for academic courses, hackathons and workshops, with a professional/educational email and one-month review allowance. Generic Trial/Developer plans do not provide API tokens for arbitrary solver submissions. D-Wave annealing/hybrid hardware is not a Shor gate-model processor.
- **Haiqu:** free SDK/platform access is application-based and the form requests institution/research-group details. It advertises direct connections to real QPUs but does not promise that provider execution charges are waived. AWS compute support requires a short proposal and budget estimate; credits pass multiple approval levels and are not guaranteed.
- **IonQ Research Credits:** up to $10,000 per accepted proposal remains available to verifiable graduate students or faculty at accredited institutions in supported countries. This is a sponsored research route, not a free individual signup entitlement.
- **AQT:** the current User Program says its usual annual open call is being restructured. Accepted non-proprietary publication-oriented collaborations may receive no-cost access, but acceptance and timing are not guaranteed; contact AQT before planning a run.

### Official sources checked on 1 December

- [Open Quantum pricing and $50/90-day Spark offer](https://www.openquantum.com/pricing)
- [Open Quantum Spark/Full credit expiry and consumption order](https://docs.openquantum.com/concepts/credits/)
- [Open Quantum live QPU vs simulator metadata](https://docs.openquantum.com/concepts/backends/)
- [IQM Resonance Starter credits and QPU access](https://iqm.tech/products/iqm-resonance/)
- [Amazon Braket supported QPU devices and regions](https://docs.aws.amazon.com/braket/latest/developerguide/braket-devices.html)
- [Amazon Braket spending-limit scope](https://docs.aws.amazon.com/braket/latest/developerguide/braket-pricing.html)
- [AWS Cloud Credit for Research eligibility](https://aws.amazon.com/braket/quantum-computing-research/)
- [Azure trial-credit restriction for QPU hardware](https://learn.microsoft.com/en-us/azure/quantum/azure-quantum-common-issues)
- [ACCESS affiliation and organizational-email requirements](https://allocations.access-ci.org/allocations-policy)
- [D-Wave LaunchPad program](https://www.dwavequantum.com/quantum-launchpad/)
- [D-Wave developer page confirming the three-month qualified-applicant trial](https://www.dwavequantum.com/solutions-and-products/developer/)
- [D-Wave Voyager](https://www.dwavequantum.com/quantum-voyager/)
- [IonQ Research Credits](https://www.ionq.com/programs/research-credits/call-for-proposals)
- [Haiqu Academic Program](https://www.haiqu.ai/academic)
- [AQT current User Program](https://aqt.lbl.gov/about-aqt/collaborate-with-us/)

**No provider account, secret, billing setting, quota, credit balance, or job authorization was changed or verified during this documentation refresh. No new hardware job was submitted.**

### Adapter/API and credential checklist (not authorization)

| Provider / route | Portable adapter / SDK | Credential and region prerequisites | Current dispatch decision |
| --- | --- | --- | --- |
| IBM Open Plan | Qiskit + `qiskit-ibm-runtime`; Runtime job/batch interface | IBM Quantum API token and Open Plan instance CRN/name; Open Plan instance region is `us-east`. Store credentials only in repository secrets. | **Disabled** until owner records a fresh balance at least as large as the full reservation. |
| Open Quantum Public Compute | OpenQASM 2/3 plus the provider's Python SDK / REST job API; normalize results into the project schema | Public Compute client credentials (client ID/secret or provider-issued key, depending on SDK version); backend IDs and live metadata are target-specific. Public QPU location/region is provider-dependent. Check Spark/Full credit order, expiry, Auto Refill, exact quote and backend status before each job. | **Not connected**. Free credits are promising, but no account, backend, quote or paid-fallback guard has been verified. |
| IQM Resonance | `iqm-client` and the Qiskit-IQM integration | Resonance account token, server URL and exact QPU calibration/backend ID. Device availability and physical location are target-specific; Starter credit balance must be checked in the live portal. | **Not connected**. Free Starter access is advertised; quota and account authorization remain unverified. |
| IonQ Cloud / Research Credits | IonQ REST API; Qiskit-IonQ, Cirq-IonQ or PennyLane plugin as appropriate | IonQ API key or partner-cloud credential. Direct IonQ Cloud and Azure/AWS partner deployments have different endpoint/region/billing paths. Research Credits require an accepted proposal and verifiable faculty/graduate-student affiliation. | **No dispatch** until a written award, exact expiry, target and no-cost balance are confirmed. |
| D-Wave Leap / LaunchPad / Voyager | D-Wave Ocean SDK and Leap solver API | Leap API token plus solver ID for custom submissions. Generic Trial/Developer plans do not supply a custom-submission token; accepted LaunchPad/Voyager access must specify API rights and quota. | **Demo-only** for generic trial. Annealing/hybrid adapter must remain separate from gate-model Shor adapters. |
| Azure Quantum | `azure-quantum` SDK and the selected provider's Qiskit/Cirq/PyTKET plugin | Azure subscription, workspace resource ID, tenant auth, provider target and supported region. Free-trial credits do not cover QPU hardware. | **No dispatch** without a provider-specific grant or approved paid budget. |
| Amazon Braket | `amazon-braket-sdk` + boto3/IAM role; common QASM/result adapter | AWS credentials/role, S3 output bucket, device ARN and supported region. Current QPU device regions: `us-east-1`, `us-west-1`, `eu-north-1`; `us-east-2` is not a supported Braket region. | **No dispatch**. Free Tier is simulator-only; QPU requires an explicit eligible research-credit award or spend approval. |
| AQT User Program / Braket IBEX-Q1 | Accepted direct-user-program SDK details are supplied by AQT; via Braket use `amazon-braket-sdk` | Direct access requires accepted collaboration and AQT-issued account/credentials. Braket target IBEX-Q1 is listed in `eu-north-1`; AWS account and S3 billing still apply. | **No dispatch**. Current public annual call is being restructured; accepted collaboration is not guaranteed. |
| CloudBank / ACCESS / NAIRR | No single quantum SDK; use the awarded cloud provider's official SDK and the allocation's identity/role | Eligible U.S. institutional PI, matching organizational emails, approved allocation and project-specific cloud budget. Provider and region depend on the award. | **Application route only**; no user eligibility or allocation assumed. |
| Haiqu Academic Program | Haiqu platform/SDK plus the selected hardware provider's SDK | Institution/research-group application and approved project. Any AWS credits or QPU-provider credits are separate approvals; underlying provider credentials and billing still apply. | **Application route only**; free platform access is not treated as free physical QPU execution. |
| Quantum Inspire | QI Tool/REST API, `quantuminspire` Python SDK, Qiskit and ProjectQ backends | Account approval, bearer token via `qi login`, exact live Tuna backend and cQASM compiler version. Tuna-5/9/17 are gate-model transmon QPUs; no numeric shot cap is published, and physical binary-controlled feed-forward is not supported on current Tuna devices. | **No dispatch** until support confirms zero-cost physical use and limits. Use QX emulator for binary-controlled measurement feed-forward; hardware can test coherent equivalents and small stabilizer circuits. |
| Google Quantum AI / Willow | Cirq for circuit construction; hardware execution interface only for approved collaborators | Google Quantum AI partner approval and provider-issued credentials; hardware endpoint/region are not public individual entitlements. | **No individual dispatch**; monitor for an open research call. |
| NERSC QCAN | NERSC allocation plus the awarded IBM QIC or QuEra provider SDK | Eligible institutional research project, NERSC account and accepted call. The 2026 cycle is treated as closed; no next-cycle allocation is verified. | **No dispatch** until a future call and award are confirmed. |

The adapters must emit a common result record (provider, backend, device calibration timestamp, circuit hash, transpiled circuit metadata, shots, measurement counts, job ID, execution timestamp, pricing/credit receipt, and error/status fields). The same circuit families may be run sequentially on separate devices and compared; QPUs are not physically pooled. A provider remains excluded from automatic dispatch until eligibility, account authorization, credentials, quota, billing safeguards and a successful non-billable preflight are all independently confirmed.

## Clarification: the two organizations abbreviated AQT (checked 2 December 2026)

Do not conflate the AQT backend exposed by Open Quantum with Berkeley Lab's Advanced Quantum Testbed:

- **Alpine Quantum Technologies (AQT), Innsbruck, Austria** is the commercial trapped-ion hardware provider. Its **IBEX Q1** (12 fully connected qubits) is exposed through Open Quantum and Amazon Braket. Open Quantum lists it as a trapped-ion target. The $50/90-day Spark offer can be used on its Public Compute route, subject to the same quote, credit-balance and no-paid-fallback checks as the other Open Quantum QPUs. See [AQT's official IBEX Q1 announcement](https://www.aqt.eu/quantum-rings-and-aqt-partner-to-bring-the-ibex-q1-trapped-ion-quantum-computer-to-open-quantum-platform/) and [Open Quantum's IBEX Q1 page](https://www.openquantum.com/providers/aqt).
- **Advanced Quantum Testbed (AQT), Lawrence Berkeley National Laboratory, California** is a separate DOE-funded superconducting-circuit research testbed. Its User Program page currently says it is being restructured and will not issue the usual annual open call. It invites prospective collaborators to contact aqt@lbl.gov; accepted non-proprietary publication-oriented work has historically received no-cost access. See [the current LBNL User Program status](https://aqt.lbl.gov/about-aqt/collaborate-with-us/).

The acronym overlap is not a shared organization, backend, processor, account, or access entitlement. The Open Quantum/Braket **IBEX Q1** route must not be described as access to the Berkeley Lab testbed.

### Open Quantum quote-only lifecycle recheck

The current SDK reference says `submit_job()` handles upload, preparation, submission, and waiting, and `auto_approve_quote` defaults to `True`. Therefore a safe cost preflight must stop at `prepare_job` (which uploads the circuit and returns a quote but does not create a job or spend credits); do not call `submit_job()` or the high-level `submit_job()` convenience method during a quote-only check. Public jobs consume Spark first and then purchased Full credits, so no paid fallback requires confirming that there are no Full credits and no Auto Refill/payment method that can top up the balance. Explicitly choose Public + Standard and compare the exact quote against Spark balance. The Open Quantum MCP server's documented default hard cap is 10 credits; do not override it.

Official references: [current pricing](https://www.openquantum.com/pricing), [credit consumption](https://docs.openquantum.com/concepts/credits/), [SDK job submission](https://docs.openquantum.com/core-sdk/job-submission/), and [MCP spend policy](https://docs.openquantum.com/mcp/tools/). No account or hardware job was created or submitted for this project.

A current-price example illustrates why the quote must be checked per task and in aggregate: the published Open Compute Rigetti Cepheus-1-108Q rate is $0.18 per task plus $0.000255 per shot. One 1,024-shot task is therefore about $0.44112. If the 21 tomography circuits in each of five repetitions are billed as 105 separate tasks, 107,520 shots cost approximately $46.3176 in total, leaving only about $3.68 of a $50 Spark grant before any price or task-model change. This is an estimate, not a quote. The MCP's documented 10-credit hard cap applies to an individual prepared job; do not assume it caps an entire multi-job experiment. Any future Open Quantum experiment should begin with one small circuit, verify the exact Public + Standard quote and remaining Spark balance, and enforce a separate aggregate ceiling. No Full credits, paid refill, or Auto Refill may be available to that account.

