# Quantum hardware provider access strategy

Last checked: 2026-11-18. Re-check provider terms before every hardware submission; access plans, credits, target availability, and prices change.

This project should pursue every legitimate no-cost or sponsored route to real QPU time. A free developer account is not necessarily free hardware access. The system must distinguish physical QPU execution from simulators and must never submit a job to a billable target unless the user has explicitly approved that cost.

## Provider matrix

| Provider / program | What is available without payment | Real hardware? | Eligibility / caveats | Project use |
|---|---|---|---|---|
| IBM Quantum Open Plan | Up to 10 minutes of QPU runtime per 28-day rolling window. A one-time promotion offers an additional 180 minutes over 12 months after 20 minutes of use and opt-in, subject to terms. | Yes | Free account; usage is tightly limited. ibm_kingston is included in the Open Plan fleet according to IBM's March 2026 announcement. | Primary gate-model hardware. Keep the scheduled run conservative and quota-aware. |
| IonQ Quantum Cloud | Free account and simulator access; hardware is a separately provisioned / paid access tier unless research credits are awarded. | Not automatically with free signup | IonQ Research Credits can award up to $10,000, but the published program requires a verifiable graduate student or faculty member at an accredited institution in a supported country. | High-value trapped-ion comparison if a legitimate eligible research sponsor/award is obtained. |
| D-Wave Leap | New Leap trial described as 1 minute of QPU or hybrid-solver time, expiring one month after signup. Qualified Leap Quantum LaunchPad participants may receive a 3-month trial. | Yes, limited trial | Voyager program is for accredited universities, non-commercial research labs, and industry associations; it is not a general individual free-QPU entitlement. | Annealing / hybrid optimization research only. Do not present it as a direct Shor or secp256k1 gate-model implementation. |
| Amazon Braket | Local simulator is free; AWS Free Tier documents one hour/month of on-demand simulator time for the first 12 months. | No free QPU entitlement established by the general Free Tier | QPU tasks are priced by device, task, and shots. AWS Cloud Credit for Research may fund eligible academic work. | Portable simulator and, only with awarded credits or explicit spend approval, QPU comparison. |
| Azure Quantum | QDK and simulators are free. | No general free physical-QPU entitlement established | Hardware providers such as IonQ and Rigetti have their own pricing. Published IonQ Aria minimum execution charges are nonzero. Azure infrastructure costs may also apply. | SDK portability and simulator validation; hardware only with verified grant/credits or explicit approval. |
| AQT Testbed User Program | Testbed access and staff support at no cost for accepted non-proprietary projects intended for publication. | Yes | Teams from academia, industry, and government labs may apply; projects typically run weeks to months. | Strong application target if we can frame a publishable, non-proprietary quantum benchmarking project. |
| CloudBank / ACCESS | Research awards can support cloud quantum access; CloudBank describes an Explore award path and a viability phase with up to approximately $10,000. | Potentially, depending on approved provider/workspace | Application and award approval required; not instant free individual access. | Potential sponsored route for multi-provider benchmarking. |
| Haiqu Academic Program | Free platform access for accepted academic research; AWS compute support may be available through an approved proposal. | Potentially | Academic program and proposal review; AWS credits are not guaranteed. | Possible multi-provider orchestration and QPU access partner if eligible. |

## Verified official references

- IBM plans and Open Plan quota: https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview
- IBM March 2026 Open Plan promotion and ibm_kingston availability: https://www.ibm.com/quantum/blog/open-plan-updates
- IBM Quantum Credits eligibility: https://www.ibm.com/quantum/quantum-credits
- IonQ Cloud access and research credits: https://www.ionq.com/quantum-cloud and https://ionq.com/programs/research-credits/call-for-proposals
- D-Wave Leap developer access and trial: https://www.dwavesys.com/solutions-and-products/developer/
- D-Wave Voyager program: https://www.dwavequantum.com/quantum-voyager/
- Amazon Braket getting started / simulator and hardware cost distinction: https://aws.amazon.com/braket/getting-started/
- Azure Quantum overview and provider pricing: https://learn.microsoft.com/en-us/azure/quantum/overview-azure-quantum and https://learn.microsoft.com/en-us/azure/quantum/azure-quantum-credits
- AQT Testbed User Program: https://aqt.lbl.gov/
- CloudBank quantum access / ACCESS Explore: https://www.cloudbank.org/training/quantum-computing-cloudbank
- Haiqu Academic Program: https://www.haiqu.ai/academic

## Execution policy

1. Maintain a provider adapter layer and common experiment/result schema. Store provider, device, SDK/compiler versions, circuit hash, transpiled circuit metadata, shots, job/task ID, timestamp, calibration context, raw counts/observables, and billing/quota metadata.
2. First run every candidate experiment on local simulators. Use physical QPUs only for questions that require real-device noise, connectivity, calibration, timing, or architecture-specific behavior.
3. Do not assume qubits from different vendors can be pooled into one coherent processor. Coordinate independent jobs and compare their results with common statistical methods.
4. Do not submit to a QPU until the exact target is confirmed as physical hardware, the account's remaining free/grant quota is known, and the expected cost is explicitly zero or covered by a verified award. Never rely on marketing language such as 'free account' as proof of free QPU execution.
5. No account-limit evasion, duplicate accounts, paid fallbacks, or automatic spending. Never ask the user to paste API keys into chat; use repository secrets or a secure provider credential mechanism.
6. For annealing hardware, design only mathematically valid Ising/QUBO or hybrid optimization experiments and compare against classical baselines. Do not conflate annealing with universal gate-model quantum algorithms.
7. Pursue academic/research programs only with truthful eligibility and project claims. The project must not claim to solve Bitcoin Puzzle #71 or imply near-term cryptanalytic capability without evidence.
