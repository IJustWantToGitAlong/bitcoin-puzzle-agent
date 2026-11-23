# Quantum resource frontier for secp256k1 and HASH160

**Research snapshot: 21 November 2026.** The values below are published estimates or component benchmarks, not executions of cryptographic attacks on hardware. Logical qubits and Toffoli/T counts are not directly interchangeable with physical qubits, wall-clock time, or different gate accounting conventions.

## Shor / ECDLP (public curve point required)

| Work | Logical qubits | Toffoli estimate | Scope / caveat |
|---|---:|---:|---|
| Babbush et al., PRX Quantum (2026) | ≤1,200 or ≤1,450 | ≤90M or ≤70M | Published resource estimates validated with a zero-knowledge proof; detailed circuit is not disclosed. Superconducting physical estimate is under 500,000 qubits under stated assumptions. |
| Schrottenloher (2026) | 1,192 space-optimized; 1,446 gate-optimized | 2^26.11 (~69.4M); 2^25.78 (~58.8M) | Explicit, reproducible logical point-addition architecture; estimates are whole Shor algorithm. The component circuits are approximate (reported failure bound ≤2^-13.3 on 10,000 random inputs); windowed addition adds 16 qubits and 3×2^16 Toffolis. |
| Initio frontier (Oct. 2026) | 1,380–2,022 | 24.87M–28.25M/run | Corporate research/preprint; complete circuits and success bounds, but Toffoli count excludes Clifford, Fourier synthesis, and physical error correction. At 1,457 qubits, 27.52M gates with 74.69% certified success, or 28.05M with 78.92%. |
| Luo et al. (July 2026) | **835** | **2^30.63 (~1.27B)** | New low-width space-optimized construction using mid-circuit measurement/feed-forward. It trades fewer qubits for substantially more Toffolis than gate-optimized estimates; the 835 figure is not the current minimum gate count. |
| Häner et al. trapped-ion architecture (Sept. 2026) | ~1,457 logical | ~39M | Architecture-aware estimate: 19,397 physical qubits and ~25.7 days; 63.3% heuristic success vs. 40.7% conservative bound. Assumptions about Q102, factories, transport, error correction, and system-scale hardware remain unvalidated. |

## Component-level circuit results (not whole Shor runs)

The September 2026 record-and-replay paper reports several window-selected point-addition operating points. Its fresh-input study found 215/100,000 failures for Jump-2 (1,162 qubits; 1.523M mean executed Toffolis), 39/100,000 for original ping-pong (1,338 qubits; 1.128M), and 0/100,000 for conservative ping-pong (1,392 qubits; 1.253M). A separate targeted repair measured 1,419 qubits, 1,524,503 static Toffolis, and 1,356,324.32985 mean executed Toffolis with 0/100,000 new sampled failures. Structured supported-input counterexamples and round/width issues remain; the authors do not establish all-input correctness or a coherent error bound. These are individual point-addition components, not complete Shor circuits. See the paper's validation and correctness sections for the qualifications.

The companion ECDSA.Fail paper reports that later submissions after its cutoff reduced the point-addition Q×T score to 1.259 billion, and a separate low-width circuit reached 813 qubits. These are **point-addition benchmark** results, not whole-Shor or Grover-oracle costs; details and correctness evidence differ by submission.

## Hash oracle / Grover

A March 2026 preprint provides a reversible P2PKH hash pipeline (SHA-256 then RIPEMD-160) with a reported peak of 1,153 logical qubits and 200,960 T gates for one forward hash. Its oracle takes a compressed public key as input; it **does not include secp256k1 scalar multiplication**. The paper's generic 160-bit one-target HASH160-preimage scenario is a different domain from Puzzle #71's 70-bit scalar interval.

For its generic single-target 160-bit P2PKH-preimage case, that preprint estimates 1,346 logical qubits, approximately 9.5×10^23 Grover iterations, 17 million physical qubits, and 1.5×10^23 seconds (about 5×10^15 years) under its surface-code model (physical error rate 10^-3 and 1 μs code cycle). These are model-dependent estimates and are not transferable to #71's 70-bit interval; that interval has fewer query iterations but its oracle must also reversibly perform elliptic-curve scalar multiplication. The preprint is supported by BTQ Technologies, so its assumptions and implementation should be independently reviewed.

Our ideal-query estimator for the restricted interval gives about 26.986 billion Grover phase-oracle iterations for one marked item in 2^70. The exact classical expected number of checks under random-order search is `(N+1)/2 = 2^69+0.5`, approximately `2^69`; the previous report rounded down by 0.5 check. This correction is negligible at this scale but matters for exact formulas. This is only query complexity. A Puzzle #71 oracle must reversibly calculate the fixed-base secp256k1 scalar multiplication, compressed-key encoding, HASH160, phase marking, and uncompute; its full gate count/depth/physical cost remains unknown. The number of oracle queries cannot be interpreted as runtime.

An updated **component-only sensitivity report** now uses the four operating points above for a 70-bit scalar, modeled as five 16-bit windows (the last is only 6 bits, but the model assigns it a full-window cost). It assumes five point-additions in scalar-multiplication compute and the same five in uncompute, across 26,986,075,409 ideal Grover iterations. Resulting elliptic-curve Toffoli totals are: Jump-2 **4.1100×10^17**, original ping-pong **3.0440×10^17**, conservative ping-pong **3.3814×10^17**, and targeted repair **3.6602×10^17**. The lower mean-count circuits have observed sampled failures or schedule/width caveats; the targeted repair's 0/100,000 sample does not remove structured counterexamples. These totals are sensitivities—not a full oracle, lower-bound proof, coherent error bound, or physical estimate. The separate HASH160 component remains **1.0846×10^16 relative-phase T-gates** across ideal Grover iterations, or **2.5255×10^16** under the cited standard-synthesis penalty. Toffolis and T gates are not combined. The report excludes the complete reversible scalar-multiplication interface, comparison/phase marking, diffuser, extra workspace, depth, fault tolerance, routing, measurements, runtime, and oracle-error accumulation. See [`reports/puzzle71_grover_oracle_component_sensitivity.json`](../reports/puzzle71_grover_oracle_component_sensitivity.json) for the exact assumptions and arithmetic.

## Ideal toy Grover simulation

The project also runs an exact small-state amplitude-amplification simulation: 4 qubits, a 16-state domain, one generic marked index, and 3 iterations. The simulator and query estimator agree at **96.1319%** success, and the state-vector probability sum remains 1.0. This validates the toy algorithm's amplitude update and query math only; it does not implement a cryptographic oracle, simulate Puzzle #71, model noise, or measure a QPU. See [`reports/grover_toy_simulation.json`](../reports/grover_toy_simulation.json).

## Odd-only signed-window recoding: transferable optimization hypothesis (22 Nov 2026)

Luo and Costello's preprint on Curve25519 describes a window-recoding technique that uses the freedom to translate Shor's period-finding output by a fixed offset. For a width-w window value a, define the centered digit a_tilde = a - 2^(w-1) and odd digit a_hat = 2*a_tilde + 1. With half-base H = (2^(-1) mod n)*P_i,

    [a_hat]H = [a_tilde]P_i + H.

The extra H is fixed for each window and independent of the input digit, so the full scalar computation differs by a fixed output translation. The sign/address encoding is bijective: sign is the inverse of the original MSB; the low w-1 bits form the address, reversed across the address range when the digit is negative. This can simplify odd-only lookup tables and removes zero-digit handling in that encoding.

**Toy verification in this repository:** all 65,536 width-16 inputs were checked for a unique centered signed-half-table (sign/address/zero) code, the centered fixed-offset identity, a unique odd-only sign/address code, odd digits in [-(2^16-1),2^16-1], and the odd fixed-translation identity in the toy additive group Z/65537Z. This is algebra simulation, not an elliptic-curve circuit or a hardware result. See the reports/odd_signed_window_recode.json report and scripts/odd_signed_window_recode.py implementation.

The preprint's more substantial portable table optimization is **signed half-tables**: it reports 2,634,744 CCX fewer gates (5.29%) than unsigned tables in its complete Curve25519 schedule. Odd-only encoding adds only **15,204 CCX** (543 per addition, 0.0322% of the signed circuit) on top of that. Neither percentage is transferred to secp256k1. The authors say the signed-half-table and odd-only encodings are portable to secp256k1, but our code tests recoding algebra only, not QROM gates. The paper's 8-torsion coset offset is not directly available on secp256k1, whose standardized base-point subgroup has cofactor 1. SEC 2 specifies h=1: https://www.secg.org/sec2-v2.pdf.

**Falsifiable next hypothesis:** first adapt signed half-tables to a secp256k1 16-bit lookup and compare the exact QROM/lookup/unlookup costs against the unsigned baseline; then measure whether odd-only encoding provides a further worthwhile reduction. Accept only after an exact circuit is compiled, resource accounting is consistent, and reversibility/exceptional-case correctness is verified. No savings are assumed.

Source: Luo & Costello, *Elliptic Curve Arithmetic for Quantum Cryptanalysis: A Study of Curve25519*, IACR ePrint 2026/2688, 30 Oct 2026, https://eprint.iacr.org/2026/2688. The paper's abstract and Sections 4.2–5 describe the odd-digit translation and the limited 15,204-CCX result.

## Relevance to Puzzle #71

- The puzzle publishes a HASH160 address, not the public curve point. Shor's ECDLP estimates above apply when the public point is known; they do not directly solve the address-only record.
- If a public point were known and the scalar were restricted to a 70-bit interval, classical bounded-DLP methods such as Pollard kangaroo would become relevant at roughly square-root interval work. That does not apply to the address-only target because the public point is absent.
- The 70-bit Grover query count is lower than the generic 160-bit hash-preimage query count, but it has a more expensive combined oracle. No full combined-oracle resource estimate has been validated.
- We have not run candidate-scalar search, generated/stored private keys, synthesized the full oracle, or executed these algorithms on a QPU.

## Sources

- Babbush et al., *Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations*, PRX Quantum (2026), https://doi.org/10.1103/j3xf-bw18
- Schrottenloher, *Optimized Point Addition Circuits for Elliptic Curve Discrete Logarithms*, https://arxiv.org/abs/2606.02235
- Luo et al., *Quantum Algorithm for Elliptic Curve Discrete Logarithms with Space-Efficient Point Addition*, https://arxiv.org/abs/2607.13816
- Häner et al., *Computing 256-bit elliptic curve discrete logarithms in 26 days on a fault-tolerant trapped-ion quantum computer with 20,000 qubits*, https://arxiv.org/abs/2609.05625
- Initio Intelligence, *A Qubit–Gate Frontier for Shor's Algorithm on secp256k1*, https://initiointelligence.com/papers/shor-secp256k1-frontier.pdf
- Long et al., *ECDSA.Fail: Open Autoresearch for Optimizing Elliptic-Curve Point Addition in Shor's Algorithm*, https://arxiv.org/abs/2609.09582
- Long et al., *Efficient Record-and-Replay Arithmetic for Quantum Elliptic-Curve Point Addition*, https://arxiv.org/abs/2609.28882
- Dallaire-Demers, *Kardashev scale Quantum Computing for Bitcoin Mining*, https://arxiv.org/abs/2603.25519 (funded/supported by BTQ Technologies; model and assumptions should be independently reviewed)


## External formally verified point-addition benchmark snapshot (23 Nov 2026)

The Yukon **ecdsa.fail Lean** challenge now reports a best promoted, Lean-kernel-verified controlled secp256k1 point-addition circuit with 1,543 logical wires, 2,022,300 Toffolis, and 1,472,251 X-basis measurements, for a Q×T score of 3,120,408,900. The challenge requires a proof certificate and replay/kernel validation; its scoring metric is a uniform bound on distinct wires multiplied by Toffoli gates. This is a **single controlled point-addition circuit**, not a full Shor ECDLP execution or a Puzzle #71 attack. It should be tracked separately from literature resource estimates and from the ECDSA.Fail record-and-replay paper, whose accounting and correctness evidence are different. Snapshot link: https://www.yukon.org/ecdsafail-lean.

The separate **CurveSmash** challenge reports 301 published computations with 1 accepted and a best published computation of 123.216767 log₂(T) for the secp256k1 discrete-log target. That is a published circuit-computation/resource score, not an executed scalar recovery; the best entry is marked awaiting review. The page shows one accepted computation at 126.0864 log₂(T), while the 123.216767 entry is not accepted. Challenge page: https://www.yukon.org/curvesmash. We have not submitted to either challenge, imported challenge code, or performed scalar search.
