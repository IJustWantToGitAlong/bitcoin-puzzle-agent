# Bitcoin Puzzle #71 research baseline

## Verified target

- Puzzle: #71
- P2PKH address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`
- HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`
- Inclusive scalar interval: `0x400000000000000000` through `0x7fffffffffffffffff`
- Exact interval size: `2^70 = 1,180,591,620,717,411,303,424`
- Exact expected candidate HASH160 checks under a uniformly located key: `(2^70+1)/2 = 2^69+0.5`, approximately `2^69`
- Nominal catalog reward: 7.1 BTC. This is a catalog figure, not a live UTXO or spendability guarantee.

The local verifier in `scripts/puzzle71_analysis.py` independently checks the Base58Check checksum, mainnet P2PKH version, decoded HASH160, and exact inclusive interval arithmetic. Its test is run by the scheduled research workflow.

## Algorithm selection

### Address-only problem

The published target is a P2PKH address (a HASH160 commitment), not the secp256k1 public point. A public-key discrete-log algorithm such as Shor, Pollard kangaroo, or baby-step giant-step is not directly applicable to a HASH160-only record. If a public point becomes available, the problem class changes and can be reassessed. Until then, the public-key reveal condition is a separate hypothesis to monitor.

If a spend reveals the public point Q = kG, the interval restriction must be used before comparing full-curve Shor estimates. The known interval has width N = 2^70, so bounded-DLP algorithms become applicable: baby-step giant-step uses O(2^35) group operations and O(2^35) storage; Pollard kangaroo has expected O(2^35) group operations with low memory (the constant depends on the walk/interval setup). That is a different classical baseline from a generic 256-bit ECDLP. The new 2026 Shor run-splitting paper estimates full secp256k1 public-point ECDLP resources and does not itself solve this bounded interval. We should compare any quantum proposal against the bounded classical baseline, not against a full 256-bit generic search. No kangaroo or BSGS search is run by this project.


### Classical and quantum complexity (high-level)

- The interval contains 2^70 possibilities. Under uniform-key location and a random sequential order, the exact expected number of checks is `(N+1)/2 = 2^69+0.5`, approximately 2^69.
- Ideal one-target Grover search over that interval has query complexity approximately (π/4)·2^35, or **about 27 billion oracle calls**. This is only a query-count result. A reversible oracle must compute the public-key mapping and address hash; arithmetic, hashing, uncomputation, error correction, and depth add substantial costs. No complete practical resource estimate for this exact address-only oracle was found.
- Shor's algorithm solves the elliptic-curve discrete logarithm when the public curve point is known. It is a different path from Grover's address-hash search. The public address does not contain the public point.
- Today's two-qubit Bell-state and CHSH experiments characterize correlations/noise; they do not expose the puzzle public key or provide a cryptanalytic advantage.

## Recent 2026 fault-tolerant resource estimates

These are **logical-circuit estimates**, not demonstrations on physical hardware. Resource tradeoffs matter: a narrow circuit can have a much larger non-Clifford gate count than a gate-optimized circuit.

- Babbush et al., *Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities* (published in PRX Quantum, Aug. 2026), report Shor estimates for secp256k1 of ≤1,200 logical qubits / ≤90 million Toffolis or ≤1,450 / ≤70 million. Their resource claims are validated by a zero-knowledge proof; the circuit details are not disclosed. The physical estimates are architecture/error-rate assumptions, not device measurements. [PRX Quantum](https://doi.org/10.1103/j3xf-bw18)
- Schrottenloher's explicit point-addition architecture (June 2026) reports 1,192 logical qubits and about 69.4M Toffolis in its space-optimized design, or 1,446 qubits and about 58.8M in its gate-optimized design. [arXiv](https://arxiv.org/abs/2606.02235)
- Initio Intelligence's October 2026 frontier reports 24.87–28.25M Toffolis across 1,380–2,022 logical qubits. At 1,457 qubits, reported designs use 27.52M gates with 74.69% certified success, or 28.05M with 78.92%. These counts exclude Clifford, Fourier synthesis, and physical error correction. This is a corporate research result, not a QPU execution. [Paper](https://initiointelligence.com/papers/shor-secp256k1-frontier.pdf)
- Luo et al. (July 2026) report a **835-logical-qubit** space-optimized construction using (2^{30.63}), about **1.27 billion Toffolis**. It uses mid-circuit measurement/feed-forward and trades gate count for width. It is the smallest width in this comparison, not the lowest gate count. [arXiv](https://arxiv.org/abs/2607.13816)
- Häner et al. (Sept. 2026) compile a trapped-ion architecture-aware estimate: about 1,457 logical qubits, 39M Toffolis, 19,397 physical qubits, and 25.7 days. They report 63.3% heuristic success and a 40.7% conservative bound. The assumed error correction, transport, factories, and system-scale device are not validated together experimentally. [arXiv](https://arxiv.org/abs/2609.05625)

A separate September 2026 record-and-replay preprint reports ~1.15k–1.42k logical qubits and ~1.30–1.36M mean Toffolis for **one window-selected point-addition component**, not a complete Shor algorithm. It reports no failures in 100,000 sampled inputs for a repair, but also identifies structured counterexamples; all-input correctness is not established. [arXiv](https://arxiv.org/abs/2609.28882)

## Restricted-domain Grover query calculation

The new reproducible estimator, `scripts/grover_query_estimator.py`, calculates ideal query counts without creating or testing candidates:

- One marked item in (N=2^{70}), assuming (M=1) is known: **26,986,075,409 Grover phase-oracle iterations** and ideal single-run success probability numerically 1.0.
- Classical random-order expected checks: (N/2=2^{69}).
- Ideal black-box query ratio: about **21.87 billion×** fewer quantum phase-oracle queries.

This is **not a runtime or gate-cost estimate**. The oracle for the restricted scalar interval must reversibly compute fixed-base secp256k1 multiplication, compressed-key encoding, SHA-256 and RIPEMD-160 HASH160, compare, phase-mark, and uncompute. Oracle Toffoli count, depth, physical qubits, and runtime are unknown. Grover's count excludes oracle synthesis, diffuser cost, fault tolerance, routing, and measurements.

A separate ideal toy simulation (4 qubits, 16 states, one generic marked index) reaches **96.1319%** success after 3 iterations; the state norm remains 1.0 and matches the query estimator. It is an amplitude-amplification sanity check only, not a cryptographic-oracle simulation or hardware experiment. See [`reports/grover_toy_simulation.json`](../reports/grover_toy_simulation.json).

A separately labeled component-only sensitivity model assumes five 16-bit windows for a 70-bit scalar, using the published Shor-compatible windowed point-addition mean of 1,684,161 Toffolis/call. Compute/uncompute would give 16,841,610 EC Toffolis per oracle and about **4.5449×10^17 EC Toffolis** across the ideal Grover iterations. The hash component is separately estimated at **1.0846×10^16 relative-phase T gates**, or **2.5255×10^16 T gates** including the cited standard-Toffoli synthesis penalty. This is not a complete oracle estimate: lookup, compare, diffuser, workspace, depth, error correction, routing, measurements, physical runtime, and empirical circuit failure are omitted. The point-addition component comes from [ECDSA.Fail](https://arxiv.org/abs/2609.09582), and the hash estimate from [the HASH160 preprint](https://arxiv.org/abs/2603.25519).

For comparison, generic one-target search over a 160-bit HASH160-preimage domain is about (9.49\times10^{23}) ideal queries, but that is a different domain and oracle. A March 2026 preprint reports a 1,153-logical-qubit P2PKH hash pipeline for hashing a compressed public key; **it does not include the elliptic-curve scalar multiplication required by this puzzle**. Its physical-cost assumptions are not independently validated. [Paper](https://arxiv.org/abs/2603.25519)

The full resource frontier and query-model report are in [`docs/quantum-resource-frontier.md`](quantum-resource-frontier.md) and [`reports/puzzle71_grover_estimate.json`](../reports/puzzle71_grover_estimate.json).

These estimates do not change the address-only distinction: Shor applies when the public curve point is known; the published #71 record currently supplies only HASH160. No candidate-scalar search has been run or is planned.

## CPU reference and chain-status checkpoint (8 December 2026)

The scheduled GitHub-hosted four-vCPU benchmark measured 19,069.842 fixed-vector checks/s with one worker and 42,388.713 checks/s with four workers (2.223× speedup). The benchmark repeats the public secp256k1 scalar-1 known-answer vector and verifies its compressed public key and HASH160; it does **not** enumerate or search Puzzle #71 candidates.

At the best measured rate, the report's arithmetic projection is about 882.6 million years for the full \(2^{70}\) interval and 441.3 million years to the expected hit under a uniform-key assumption. This is only a short-run CPU reference projection, sensitive to runner contention and sustained-rate assumptions; it is not a feasibility proof and not a search result. The exact measurements and limitations are in [reports/puzzle71_benchmark.json](../reports/puzzle71_benchmark.json).

The same scheduled check, timestamped 2026-12-08 01:00:29 UTC, reported the public catalog still marks Puzzle #71 unsolved and the catalog dataset unchanged (160 records: 83 marked solved and 77 unsolved). A separate [mempool.space address snapshot](https://mempool.space/api/address/1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU) reported 75 funded transactions, zero spent transactions, a confirmed balance of 710,198,116 satoshis (7.10198116 BTC), and no pending mempool activity. No spend from this P2PKH address was seen at that timestamp, so the public point has not been revealed by a spend from this address. This is a timestamped third-party explorer observation, not proof that the key is unknown through every possible external source. See [reports/latest.md](../reports/latest.md) and [reports/puzzle71_chain_status.json](../reports/puzzle71_chain_status.json).

No candidate private keys were generated or searched, no transaction was constructed or signed, and no physical QPU execution occurred in this checkpoint.

## GPU feasibility checkpoint (external claims, not our measurements)

The CPU benchmark is not the final word on GPU throughput, so the project records
two public, third-party GPU performance claims as optimistic scenarios:

- [secp256-cuda](https://github.com/reusteur73/secp256-cuda) reports 54.8 million
  keys/s on a GTX 1080 Ti.
- [cuda-vanity-secp256k1](https://github.com/FlareCO/cuda-vanity-secp256k1)
  reports about 2.19 billion keys/s on an RTX 3090.

If those rates transferred directly to this exact candidate-check workload,
the RTX 3090 figure would imply roughly 17,083 years for the full interval and
8,541 years to the expected hit under a uniform-key assumption. These are
optimistic extrapolations, not measured Puzzle #71 search rates: the projects
use different optimizations, batching, GLV transformations, and throughput
counting conventions. The machine and sustained rate have not been independently
verified by this repository.

The reproducible scenario calculation is
`scripts/puzzle71_gpu_feasibility.py`; it deliberately does not generate
candidate keys or run a search. A real benchmark requires an NVIDIA GPU and
CUDA-capable host. GitHub-hosted `ubuntu-latest` is not a GPU runner; GitHub
supports routing GPU jobs to a suitably configured self-hosted runner with a
custom `gpu` label. See
[GitHub's self-hosted runner label documentation](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/use-in-a-workflow).

**Next gate:** identify the available GPU (exact model and VRAM), then run a
short, fixed-public-vector validation/benchmark on that machine. Do not install
a CUDA workload on the standard hosted runner or interpret a vanity benchmark's
headline rate as proof that Puzzle #71 is solvable.
## Public pool progress snapshot (27 November 2026)

Puzzle #71 remains marked unsolved in the repository's catalog check. Two third-party dashboards report different states; their coverage is not additive and neither is independently audited by this repository.

- **btcpuzzle.info:** 355,016 / 33,554,432 ranges (1.058030%); current reported rate 100.6 billion keys/s; 24-hour average 174.29 billion keys/s; 41 workers active in the last hour and 57 online. It reports 18 ranges finished in the last hour and 428 in 24 hours. One range is \(2^{45}\) keys, so the range counter corresponds to 12,491,015,041,488,781,312 key positions if every counted range is fully scanned. The page reports 15.06 Pkeys over 24 hours. These are pool claims, not independently verified candidate checks. Source: [Puzzle #71 pool page](https://btcpuzzle.info/puzzles/71).
- **p71.org compute:** the live page currently says **“No GPUs running yet”** and displays zero keys checked, zero GPUs, zero GPU-hours, and $0 used/left/funded. Its linked public JSON is still dated 6 October 2026 and contains a $10,000 purchase record for 24 RTX 4090s, but the page's current computed counters are zero. The prior 23 November snapshot had reported 598,763,443,104,000,000 keys and $298 remaining; those nonzero figures are not corroborated by the current UI and must be treated as stale/unverified. Sources: [compute dashboard](https://p71.org/compute) and [underlying JSON](https://p71.org/data/compute.json).

Do not sum the dashboards. The p71.org UI/data discrepancy is recorded in [reports/puzzle71_external_pool_snapshot.json](../reports/puzzle71_external_pool_snapshot.json). This repository does not search candidate scalars.

## New complete Shor ECDLP resource result (24 November 2026)

A public Lean challenge has now validated and merged a full secp256k1 Shor ECDLP circuit candidate: 1,615 logical qubits, 240,353,597 T-model gates, and 388,171,059,155 qubits×T-model, with a formally proved recovery probability of at least 99% for any nonzero public point Q=d·G. The benchmark was accepted by the challenge's Lean judge, replayed through its kernel harness, and uses only the standard Lean axioms. Its score is 4.40% below the prior promoted record, but the official leaderboard still showed the prior 406,052,643,600 record at snapshot time; the new score is a validated merged candidate pending promotion.

This is a full logical ECDLP resource result, not a QPU execution or a physical-qubit/runtime estimate. The cost model uses 7 per CCX and 1 per phase rotation P. The reported 34,336,228 Toffoli count is a derived upper bound, and the 4×10^15 non-Clifford value is a derived upper bound equal to the gate-slot limit.

**It does not directly solve Puzzle #71.** The challenge's Shor circuit requires a public secp256k1 point Q. Puzzle #71 currently publishes only a P2PKH HASH160 address. The address-only target still requires a reversible scalar-multiplication-plus-HASH160 oracle for Grover-style search. No public point was revealed by this resource benchmark, and our project did not generate or search candidate private scalars.

Detailed provenance, exact score arithmetic, promotion status, and the distinction from point-addition-only scoreboards are documented in verified-shor-ecdlp-challenge.md and quantum-resource-frontier.md.

## Classical ECDLP asymptotic research result (24 November 2026)

Kaarelson's version-2 research artifact claims a Las Vegas algorithm for ECDLP on every elliptic curve over a prime field with expected time p^(2/m+o(1)) for every fixed m; for m >= 5, this is asymptotically below Pollard rho's p^(1/2). The construction combines Semaev-style index calculus with a fast decomposition/counting step: find R = P_1 + ... + P_m with each x(P_i) < ceil(p^(1/m)). This is a classical public-point ECDLP route, not a quantum algorithm and not a HASH160 preimage attack.

Formalization boundary matters. The v2 repository proves the decomposition-counting theorem countingRate_all in Lean for every m. Its index-calculus modules formalize relation-lattice, recovery and CRT components, but the reduction carries named analytic hypotheses for coverage, group order/factorization, and sparse-linear-algebra cost. The crossover schedule checks arithmetic, not the full counting-engine theorem, the free-schedule assumption R1, or the base-case lemma. The paper's complete ECDLP complexity claim therefore remains a paper-level theorem supported by Lean subproofs and toy/numerical checks, not one unconditional Lean theorem covering every analytic input. The repository README identifies the paper as a research artifact and says its IACR ePrint identifier is to appear.

The asymptotic crossover is far beyond 256-bit curves. The exact Lean-checked L173 schedules give log2(log2(p)) >= 43,717,832 for the free schedule and 62,914,220 for the paper schedule; the v2 README rounds these to 4.372e7 and 6.292e7. For the exact secp256k1 field prime, high-precision Decimal arithmetic gives log2(log2(p)) = 7.999999... , essentially 8. The free-schedule threshold is therefore 5,464,729 times the secp256k1 value even in this already logarithmic metric; the paper-schedule threshold is 7,864,277.5 times. In equivalent form, the free-schedule crossover requires log2(p) >= 2^43,717,832, or p >= 2^(2^43,717,832). This is a theoretical asymptotic result, not a practical attack on secp256k1.

The result is useful as a research lead because it connects ECDLP index calculus to a new subexponential counting engine, but it does not change the current algorithm choice for a 256-bit public-point ECDLP. It also does not directly apply to Puzzle #71: the published target is a P2PKH HASH160 address, not the public curve point required by ECDLP algorithms. Even if a public point were later revealed, the reported crossover is astronomically beyond this curve.

Reproducible calculation and scope checks:
- scripts/classical_ecdlp_frontier.py
- tests/test_classical_ecdlp_frontier.py
- reports/classical_ecdlp_frontier.json

Sources: [Kaarelson, fast-ecdlp repository](https://github.com/kaarelkaarelson/fast-ecdlp) and [version-2 proof/formalization notes](https://github.com/kaarelkaarelson/fast-ecdlp/blob/main/v2/README.md). No candidate scalars were generated or searched.

## On-chain public-key reveal monitor (27 November 2026)

The mempool.space public address API was checked at 2026-11-27 18:38:14 UTC and reports **7.10196696 BTC confirmed**, 73 funded outputs, **0 spent outputs**, and zero pending balance/UTXOs. This snapshot is consistent with no outputs from this address having been spent; therefore no spend from this P2PKH address has revealed its public key. This does **not** prove the public key is unknown globally: it could have been reused in another script/address or published elsewhere. Source: [mempool.space address page](https://www.mempool.space/address/1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU).

This condition matters because spending a legacy P2PKH output reveals the public key in the input scriptSig. If that happens, the problem class changes: public-point ECDLP methods become relevant to the revealed point (although the address-only target and bounded interval still need to be handled correctly).

The new read-only monitor, [scripts/puzzle71_chain_status.py](../scripts/puzzle71_chain_status.py), checks the mempool.space public address API's confirmed and mempool funded/spent output counts. It reports whether a confirmed or pending spend from this specific P2PKH address has revealed the public key. If the API is unavailable or malformed, it reports **unknown**, never silently treating missing data as evidence that no spend occurred. Global public-key disclosure through other addresses/scripts or external sources is explicitly marked not assessed. It runs in the scheduled research workflow and writes [reports/puzzle71_chain_status.json](../reports/puzzle71_chain_status.json).

This monitor reads public address statistics only. It does not inspect or derive private keys, search the scalar interval, construct or sign transactions, or claim to prove anything beyond the timestamped explorer response. The API is third-party data and can lag or be unavailable.


Independent explorer cross-check (25 November 2026): the [AtomicWallet Bitcoin explorer](https://bitcoin.atomicwallet.io/address/1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU) separately reports 73 transactions, 7.10196696 BTC total received, 0 BTC total sent, and a final balance of 7.10196696 BTC. This agrees with the mempool.space snapshot and supports the conclusion that no output from this address has yet been spent. It does not rule out reuse or disclosure of the same public key elsewhere. Both are third-party explorer views, not a substitute for independently validating Bitcoin consensus data.


## Cat-qubit Shor resource estimate (27 November 2026)

Pappalardo et al., IACR ePrint 2026/2665 / arXiv:2610.37839, report an architecture-specific superconducting cat-qubit estimate of at most about 30,000 physical cat qubits and about one hour for secp256k1 ECDLP. The estimate assumes a 1 microsecond error-correction cycle, 10 microsecond reaction time, phase-flip probability \(p_Z=5\times10^{-4}\), and negligible bit flips (roughly a 100-year bit-flip time). RSA-2048 is the configuration fully compiled to physical layout and schedule; the ECDLP estimate reuses compiled operations and is an upper-bound estimate, not an equally complete physical schedule. The paper also proposes FFDLP-512 as an intermediate benchmark at about 6,700 cat qubits and 21 minutes.

This is not a physical QPU execution and does not mean such a machine currently exists. It is a public-point ECDLP estimate; Puzzle #71 remains an address-only HASH160 target, so this does not supply the missing reversible HASH160 oracle. See [quantum-resource-frontier.md](quantum-resource-frontier.md) for assumptions and comparisons.
