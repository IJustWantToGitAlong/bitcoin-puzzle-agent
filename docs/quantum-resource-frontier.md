# Quantum resource frontier for secp256k1 and HASH160

**Research snapshot: 20 November 2026.** The values below are published estimates or component benchmarks, not executions of cryptographic attacks on hardware. Logical qubits and Toffoli/T counts are not directly interchangeable with physical qubits, wall-clock time, or different gate accounting conventions.

## Shor / ECDLP (public curve point required)

| Work | Logical qubits | Toffoli estimate | Scope / caveat |
|---|---:|---:|---|
| Babbush et al., PRX Quantum (2026) | ≤1,200 or ≤1,450 | ≤90M or ≤70M | Published resource estimates validated with a zero-knowledge proof; detailed circuit is not disclosed. Superconducting physical estimate is under 500,000 qubits under stated assumptions. |
| Schrottenloher (2026) | 1,192 space-optimized; 1,446 gate-optimized | 2^26.11 (~69.4M); 2^25.78 (~58.8M) | Explicit, reproducible logical point-addition architecture; estimates are whole Shor algorithm. The component circuits are approximate (reported failure bound ≤2^-13.3 on 10,000 random inputs); windowed addition adds 16 qubits and 3×2^16 Toffolis. |
| Initio frontier (Oct. 2026) | 1,380–2,022 | 24.87M–28.25M/run | Corporate research/preprint; complete circuits and success bounds, but Toffoli count excludes Clifford, Fourier synthesis, and physical error correction. At 1,457 qubits, 27.52M gates with 74.69% certified success, or 28.05M with 78.92%. |
| Luo et al. (July 2026) | **835** | **2^30.63 (~1.27B)** | New low-width space-optimized construction using mid-circuit measurement/feed-forward. It trades fewer qubits for substantially more Toffolis than gate-optimized estimates; the 835 figure is not the current minimum gate count. |
| Häner et al. trapped-ion architecture (Sept. 2026) | ~1,457 logical | ~39M | Architecture-aware estimate: 19,397 physical qubits and ~25.7 days; 63.3% heuristic success vs. 40.7% conservative bound. Assumptions about Q102, factories, transport, error correction, and system-scale hardware remain unvalidated. |

## Component-level circuit results (not whole Shor runs)

A Sept. 2026 record-and-replay point-addition preprint reports circuits around 1,151 logical qubits and 1.299M mean executed Toffolis for an individual window-selected point addition; a repair is reported around 1,419 qubits and 1.356M mean executed Toffolis with no detected failures on a further 100,000 sampled inputs. The authors still identify structured counterexamples and explicitly do not establish all-input correctness. Do not multiply these component figures into a whole Shor estimate without a correct circuit, operation count, and comparable accounting.

The companion ECDSA.Fail paper reports that later submissions after its cutoff reduced the point-addition Q×T score to 1.259 billion, and a separate low-width circuit reached 813 qubits. These are **point-addition benchmark** results, not whole-Shor or Grover-oracle costs; details and correctness evidence differ by submission.

## Hash oracle / Grover

A March 2026 preprint provides a reversible P2PKH hash pipeline (SHA-256 then RIPEMD-160) with a reported peak of 1,153 logical qubits and 200,960 T gates for one forward hash. Its oracle takes a compressed public key as input; it **does not include secp256k1 scalar multiplication**. The paper's generic 160-bit one-target HASH160-preimage scenario is a different domain from Puzzle #71's 70-bit scalar interval.

For its generic single-target 160-bit P2PKH-preimage case, that preprint estimates 1,346 logical qubits, approximately 9.5×10^23 Grover iterations, 17 million physical qubits, and 1.5×10^23 seconds (about 5×10^15 years) under its surface-code model (physical error rate 10^-3 and 1 μs code cycle). These are model-dependent estimates and are not transferable to #71's 70-bit interval; that interval has fewer query iterations but its oracle must also reversibly perform elliptic-curve scalar multiplication. The preprint is supported by BTQ Technologies, so its assumptions and implementation should be independently reviewed.

Our ideal-query estimator for the restricted interval gives about 26.986 billion Grover phase-oracle iterations for one marked item in 2^70. The exact classical expected number of checks under random-order search is `(N+1)/2 = 2^69+0.5`, approximately `2^69`; the previous report rounded down by 0.5 check. This correction is negligible at this scale but matters for exact formulas. This is only query complexity. A Puzzle #71 oracle must reversibly calculate the fixed-base secp256k1 scalar multiplication, compressed-key encoding, HASH160, phase marking, and uncompute; its full gate count/depth/physical cost remains unknown. The number of oracle queries cannot be interpreted as runtime.

An **optimistic component-only sensitivity scenario** uses the ECDSA.Fail paper's Shor-compatible 16-bit windowed-addition variant (1,684,161 mean executed Toffolis/call, 1,162 logical qubits, empirical success 0.99809 on 100,000 random inputs) as a cost proxy for each of five windows in a 70-bit fixed-base scalar multiplication. Compute/uncompute gives 16,841,610 EC Toffolis per phase oracle; multiplying by the ideal Grover query count yields **4.5449×10^17 EC Toffolis**. Separately, the cited hash paper's 200,960 relative-phase T-gates per forward P2PKH hash gives 401,920 T-gates per compute/uncompute oracle and **1.0846×10^16 T-gates** across Grover iterations. Its standard-Toffoli synthesis penalty adds 266,970 T-gates per forward hash; with that penalty the scenario is 935,860 T-gates per oracle and **2.5255×10^16 T-gates** across iterations. These are separate resource metrics and must not be combined. This is a sensitivity scenario—not a full oracle, physical estimate, or lower-bound proof. It omits table lookup, compare, diffuser, extra workspace, depth, fault tolerance, routing, measurements, and runtime; it also assumes the point-add component transfers and ignores its empirical failure rate.

## Ideal toy Grover simulation

The project also runs an exact small-state amplitude-amplification simulation: 4 qubits, a 16-state domain, one generic marked index, and 3 iterations. The simulator and query estimator agree at **96.1319%** success, and the state-vector probability sum remains 1.0. This validates the toy algorithm's amplitude update and query math only; it does not implement a cryptographic oracle, simulate Puzzle #71, model noise, or measure a QPU. See [`reports/grover_toy_simulation.json`](../reports/grover_toy_simulation.json).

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
