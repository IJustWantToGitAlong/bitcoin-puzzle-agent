# secp256k1 quantum-resource literature checkpoint (2026-12-12)

## Scope

This note compares two 2026 fault-tolerant Shor resource studies for the 256-bit elliptic-curve discrete logarithm problem (ECDLP) on secp256k1. These are theoretical architecture/resource estimates, not demonstrations on existing hardware and not Puzzle #71 solutions.

## Study A: superconducting-oriented resource frontier

Ryan Babbush et al., “Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations,” *PRX Quantum* 7 (2026), 031001; arXiv:2603.28846.

- Reported logical alternatives: at most 1,200 logical qubits and 90 million Toffoli gates, or at most 1,450 logical qubits and 70 million Toffoli gates.
- The paper discusses superconducting architectures with physical error rate 10^-3 and planar connectivity, estimating execution in minutes with fewer than 500,000 physical qubits under its architecture assumptions.
- The authors use a zero-knowledge proof to validate resource results without disclosing attack vectors. This limits independent reproduction of the complete circuit from the public paper.
- The paper distinguishes fast-clock architectures from slow-clock neutral-atom and trapped-ion architectures.

Primary references:
- https://arxiv.org/abs/2603.28846
- https://journals.aps.org/prxquantum/abstract/10.1103/j3xf-bw18
- https://research.google/pubs/securing-elliptic-curve-cryptocurrencies-against-quantum-vulnerabilities-resource-estimates-and-mitigations/

## Study B: trapped-ion Walking Cat architecture

Thomas Häner et al., “Computing 256-bit elliptic curve discrete logarithms in 26 days on a fault-tolerant trapped-ion quantum computer with 20,000 qubits,” arXiv:2609.05625 (posted September 2026).

- Logical circuit: approximately 1,450 logical qubits and 40 million Toffoli gates.
- Architecture estimate: 19,397 physical qubits and approximately 25.7 days.
- Reported estimated success probability: 63%.
- The paper describes architecture-specific compilation, routing, cat-state resources, a fast CCZ magic-state factory, depth-one CCZ injection, and parallel logical measurement.
- Its logical success lower bound and physical architecture estimate are different claims: the latter depends on the proposed trapped-ion hardware model and compiled schedule.

Primary reference:
- https://arxiv.org/abs/2609.05625

## Why the headline numbers are not directly interchangeable

The two studies optimize different hardware models and assumptions. A Toffoli count alone does not determine runtime. Comparisons must retain at least:

1. Logical qubit count and the meaning of a logical qubit in each architecture.
2. Non-Clifford gate type (Toffoli/CCZ), count, parallel depth, and magic-state production rate.
3. Physical error model, code distance, syndrome/measurement schedule, and target logical failure probability.
4. Connectivity, routing overhead, communication operations, and ancilla recycling.
5. Clock time, queue/availability assumptions, and the definition of success probability.

Do not average the physical-qubit counts or runtimes. They are architecture-specific estimates, not measurements from comparable machines.

## Relevance to this repository

The repository's reversible F13/F17 arithmetic and Eisenstein-ring experiments are small-field software constructions. They can test algebraic identities, reversible basis-state behavior, ancilla restoration, and phase corrections. They do not yet provide a complete compiled secp256k1 Shor circuit.

The repository's fixed-scalar=1 secp256k1 + HASH160 benchmark measures repeated evaluation of one public known-answer vector. It does not enumerate candidate scalars. Its rate is useful as a classical implementation microbenchmark, but its interval-time projection is illustrative only: it assumes the fixed-vector timing represents every candidate and does not measure candidate generation, memory effects, or a real search.

## Puzzle #71 distinction: ECDLP versus HASH160 preimage

Puzzle #71's published target is a mainnet P2PKH address with HASH160:
`f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`.

The public catalog does not supply the corresponding secp256k1 curve point. Shor ECDLP resource estimates apply to a known public curve point; they are not, by themselves, a complete attack on an address-only HASH160 target. A hash-preimage oracle is a separate requirement. Grover's quadratic query scaling is only a query-complexity statement until a reversible public-key derivation, serialization, SHA-256, and RIPEMD-160 oracle is costed and compiled with error correction.

No candidate-scalar search, private-key generation/storage, wallet access, or transaction signing is part of this project.

## Engineering implications / falsifiable next work

1. Keep the existing F13/F17 circuits as correctness fixtures, not as evidence of 256-bit scalability.
2. Extend the resource ledger so every proposed arithmetic improvement reports logical qubits, Toffoli/CCZ count, depth, ancilla peak, and explicit assumptions.
3. Compare Fermat inversion and reversible Euclidean inversion on identical small-field circuits; prove a worst-case iteration bound before accepting any fixed transcript width.
4. Integrate actual affine arithmetic with the measurement-aware accumulator and verify phase/ancilla correctness before projecting to 256 bits.
5. Keep the HASH160 oracle separate from the known-public-point ECDLP resource frontier.

## Evidence classification

- **Published theoretical estimates:** the two papers above.
- **Repository measurements:** offline CPU timings and exact small-field circuit simulations only.
- **Not demonstrated:** a fault-tolerant secp256k1 Shor execution, a complete Puzzle #71 Grover oracle, quantum speedup, or a Puzzle #71 solution.
- **Hardware policy:** no cloud compute or QPU job is authorized by this note. AWS remains permanently excluded; all other physical hardware requires explicit approval for the specific submission.
