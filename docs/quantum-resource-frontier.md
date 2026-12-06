# Quantum resource frontier for secp256k1 and HASH160

**Research snapshot: 27 November 2026.** The values below are published estimates or component benchmarks, not executions of cryptographic attacks on hardware. Logical qubits and Toffoli/T counts are not directly interchangeable with physical qubits, wall-clock time, or different gate accounting conventions.

## Shor / ECDLP (public curve point required)

| Work | Logical qubits | Toffoli estimate | Scope / caveat |
|---|---:|---:|---|
| Babbush et al., PRX Quantum (2026) | ≤1,200 or ≤1,450 | ≤90M or ≤70M | Published resource estimates validated with a zero-knowledge proof; detailed circuit is not disclosed. Superconducting physical estimate is under 500,000 qubits under stated assumptions. |
| Schrottenloher (2026) | 1,192 space-optimized; 1,446 gate-optimized | 2^26.11 (~69.4M); 2^25.78 (~58.8M) | Explicit, reproducible logical point-addition architecture; estimates are whole Shor algorithm. The component circuits are approximate (reported failure bound ≤2^-13.3 on 10,000 random inputs); windowed addition adds 16 qubits and 3×2^16 Toffolis. |
| Initio frontier (Oct. 2026) | 1,380–2,022 | 24.87M–28.25M/run | Corporate research/preprint; complete circuits and success bounds, but Toffoli count excludes Clifford, Fourier synthesis, and physical error correction. At 1,457 qubits, 27.52M gates with 74.69% certified success, or 28.05M with 78.92%. |
| Luo et al. (July 2026, v3) | **835** | **2^30.88 (~1.98B)** | Version-pinned v3 concrete secp256k1 estimate. Low-width construction using mid-circuit measurement/feed-forward; it trades fewer qubits for more Toffolis than gate-optimized estimates. |
| Häner et al. trapped-ion architecture (Sept. 2026) | ~1,457 logical | ~39M | Architecture-aware estimate: 19,397 physical qubits and ~25.7 days; 63.3% heuristic success vs. 40.7% conservative bound. Assumptions about Q102, factories, transport, error correction, and system-scale hardware remain unvalidated. |

## Component-level circuit results (not whole Shor runs)

The September 2026 record-and-replay paper reports several window-selected point-addition operating points. Its fresh-input study found 215/100,000 failures for Jump-2 (1,162 qubits; 1.523M mean executed Toffolis), 39/100,000 for original ping-pong (1,338 qubits; 1.128M), and 0/100,000 for conservative ping-pong (1,392 qubits; 1.253M). A separate targeted repair measured 1,419 qubits, 1,524,503 static Toffolis, and 1,356,324.32985 mean executed Toffolis with 0/100,000 new sampled failures. Structured supported-input counterexamples and round/width issues remain; the authors do not establish all-input correctness or a coherent error bound. These are individual point-addition components, not complete Shor circuits. See the paper's validation and correctness sections for the qualifications.

The companion ECDSA.Fail paper reports that later submissions after its cutoff reduced the point-addition Q×T score to 1.259 billion, and a separate low-width circuit reached 813 qubits. These are **point-addition benchmark** results, not whole-Shor or Grover-oracle costs; details and correctness evidence differ by submission.

The same September 2026 paper's controlled cleanup ablation reports that split-address, X-basis measurement-based QROM unloading reduces mean executed Toffolis by **9.56%** for Jump-2 and **12.50%** for ping-pong without increasing peak width, saving about **161,000 static Toffolis** in each matched comparison. The method measures the loaded payload in the X basis, decodes low/high address halves into one-hot flags, applies measurement-conditioned CZ phase corrections for table-one rows, and uncomputes the decoders. Our new width-2 toy simulator reproduces the phase correction on a two-bit address/one-bit payload, with 4 decoder Toffolis and 3 conditional CZs for the test table; it restores the address state and cleans all flags in both measurement branches. This is a primitive-level verification, not the full 16-bit/256-bit QROM or the paper's point-addition kernel. The 1 December 2026 fresh-input sensitivity report exposes why sampled correctness is not enough:

| Point-addition candidate | Validation failures | Sample size | Remaining issue |
|---|---:|---:|---|
| Windowed Jump-2 | 215 | 100,000 | Observed functional failures |
| Windowed ping-pong | 39 | 100,000 | Observed functional failures |
| Conservative windowed ping-pong | 0 | 100,000 | Separate schedule analysis found 6/10,000,000 inputs exceeding the 736-round budget |
| Targeted zero-payload repair | 0 | 100,000 | Structured supported-input counterexamples remain; no coherent error bound |

The conservative ping-pong component is modeled at 1.253 million mean executed Toffolis per windowed point addition; assigning five full-width windows gives 12.53 million EC Toffolis per phase-oracle compute/uncompute pair and about 3.381×10^17 across 26.986 billion ideal Grover iterations. The HASH160 component is separate: 401,920 relative-phase T gates per compute/uncompute pair (about 1.085×10^16 over those iterations), or 935,860 standard-synthesis T gates per pair (about 2.526×10^16 total). These are component-only sensitivity totals, not a complete Grover oracle: comparison, phase marking, diffuser, extra ancillas, depth, routing, fault tolerance, and physical runtime remain omitted. Toffoli and T-gate totals are different resources and must not be added.

Thus none of these point-addition candidates is currently established as a correct coherent 256-bit oracle. The zero-failure samples are encouraging engineering signals, not proofs. See [arXiv:2609.28882](https://arxiv.org/abs/2609.28882) and the [pinned split-phase implementation](https://github.com/jieyilong/ecdsafail-circuit-evidence/blob/d6a93d1baaa2cc472278d2b419ef41d2d4708074/experiments/10-targeted-repair/source/src/point_add/trailmix_ludicrous/qrom_split_phase.rs).

## Hash oracle / Grover

A March 2026 preprint provides a reversible P2PKH hash pipeline (SHA-256 then RIPEMD-160) with a reported peak of 1,153 logical qubits and 200,960 T gates for one forward hash. Its oracle takes a compressed public key as input; it **does not include secp256k1 scalar multiplication**. The paper's generic 160-bit one-target HASH160-preimage scenario is a different domain from Puzzle #71's 70-bit scalar interval.

For its generic single-target 160-bit P2PKH-preimage case, that preprint estimates 1,346 logical qubits, approximately 9.5×10^23 Grover iterations, 17 million physical qubits, and 1.5×10^23 seconds (about 5×10^15 years) under its surface-code model (physical error rate 10^-3 and 1 μs code cycle). These are model-dependent estimates and are not transferable to #71's 70-bit interval; that interval has fewer query iterations but its oracle must also reversibly perform elliptic-curve scalar multiplication. The preprint is supported by BTQ Technologies, so its assumptions and implementation should be independently reviewed.

Our ideal-query estimator for the restricted interval gives about 26.986 billion Grover phase-oracle iterations for one marked item in 2^70. The exact classical expected number of checks under random-order search is `(N+1)/2 = 2^69+0.5`, approximately `2^69`; the previous report rounded down by 0.5 check. This correction is negligible at this scale but matters for exact formulas. This is only query complexity. A Puzzle #71 oracle must reversibly calculate the fixed-base secp256k1 scalar multiplication, compressed-key encoding, HASH160, phase marking, and uncompute; its full gate count/depth/physical cost remains unknown. The number of oracle queries cannot be interpreted as runtime. The report's floating-point success field rounds to 1.0 at 70 bits; it is not exactly 100%. The report now also records the exact Grover success expression and the conservative rational lower bound (N−2M)/(N−M). For N=2^70 and M=1 this is (2^70−2)/(2^70−1), while the float is explicitly marked as rounded.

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


## 24 November 2026 update: verified full Shor ECDLP and distinct point-addition frontiers

The public ShorECDLP Lean challenge now has a validated, merged candidate for a complete secp256k1 ECDLP recovery circuit: 1,615 logical qubits × 240,353,597 T-model = **388,171,059,155 Q×T**, with a formally proved recovery probability of at least 99% for every nonzero public point Q=d·G. Its Toffoli figure is a derived upper bound of 34,336,228; the artifact's 4×10^15 non-Clifford figure is a derived upper bound equal to the gate-slot limit, not an exact gate count.

The candidate was accepted by the Lean judge in [benchmark run 45359165242](https://github.com/Layr-Labs/shor-ecdlp-lean/actions/runs/45359165242), merged through [PR #213](https://github.com/Layr-Labs/shor-ecdlp-lean/pull/213), and committed at [c208938](https://github.com/Layr-Labs/shor-ecdlp-lean/commit/c208938de6f580f8b95c3517239dc19fb31dd23b). Kernel replay passed for 12 entrant modules and the proof used only the standard Lean axioms. The score is 4.40% below the previous promoted 406,052,643,600 record, but the official leaderboard still displayed the old promoted score when this snapshot was taken. Treat 388,171,059,155 as a validated merged candidate pending promotion, not the current official record.

The full Shor challenge uses T-model = 7 per CCX + 1 per phase rotation P. It is a complete logical ECDLP protocol score, not physical hardware runtime, physical-qubit count, or an execution on a QPU. The challenge contract proves at least 99% recovery for a public curve point. It does not solve an address-only HASH160 target.

The live ecdsa.fail Lean point-addition challenge updated its promoted controlled point-addition record to 1,543 logical wires × 2,015,277 Toffolis = **3,109,572,411 Q×Toffoli**, with 1,448,820 X-basis measurements (page snapshot 24 Nov 10:54 UTC). The separate ECDSA.Fail Open Autoresearch resource page reports a 20 Nov point-addition record of 1,227 qubits × 721,696 Toffolis = **885,520,992 Q×Toffoli** (page checked 24 Nov). Both are point-addition-only benchmarks, not complete Shor protocols. Their qubits×Toffoli metric must not be compared directly with the full Shor challenge's qubits×T-model metric.

The reproducible snapshot, exact score arithmetic, candidate/promotion status, and scope checks are in reports/external_shor_ecdlp_snapshot.json, scripts/verify_external_shor_ecdlp_snapshot.py, and docs/verified-shor-ecdlp-challenge.md.

**Puzzle #71 remains address-only:** its public target is a P2PKH HASH160 address, not a public curve point. This Shor result would matter if the public point were independently revealed; it does not remove the reversible HASH160-oracle requirement for the currently published target. No candidate scalar was searched and no physical quantum device executed this circuit.

## Classical ECDLP asymptotic frontier (not practical at 256 bits)

Kaarelson's 2026 v2 research artifact claims a Las Vegas Semaev index-calculus algorithm with expected p^(2/m+o(1)) time for every fixed m, asymptotically beating Pollard rho for m >= 5. The Lean repository proves the fast decomposition/counting theorem, and formalizes relation-lattice/recovery components with named analytic hypotheses; the full end-to-end ECDLP complexity theorem and some crossover inputs remain paper-level, not a single unconditional Lean proof. The repository lists the IACR ePrint identifier as to appear.

The exact Lean-checked v2 schedules give log2(log2(p)) >= 43,717,832 for the free schedule and 62,914,220 for the paper schedule (the README rounds these to 4.372e7 and 6.292e7). secp256k1 is approximately 8 in that metric, so the free-schedule threshold is 5,464,729 times farther away even in log-log space. This asymptotic improvement has no practical impact on current 256-bit curves. It requires a public curve point and does not attack a HASH160-only P2PKH address.

The exact high-precision arithmetic is reproduced by [scripts/classical_ecdlp_frontier.py](../scripts/classical_ecdlp_frontier.py), tested by [tests/test_classical_ecdlp_frontier.py](../tests/test_classical_ecdlp_frontier.py), and recorded in [reports/classical_ecdlp_frontier.json](../reports/classical_ecdlp_frontier.json). Sources: [paper repository](https://github.com/kaarelkaarelson/fast-ecdlp), [v2 formalization notes](https://github.com/kaarelkaarelson/fast-ecdlp/blob/main/v2/README.md).

## 25 November 2026 update: multi-run Shor resource frontier

Guang, Xiong, Chen and Gao, *How Small Can a Single Shor Run Be? Limits and Constructions for secp256k1* ([arXiv:2611.31585](https://arxiv.org/abs/2611.31585), submitted 23 Nov; PDF dated 25 Nov; [code and data](https://github.com/a85tract/secp256k1-shor-runs)), study the maximum coherent-run volume under a total-volume budget. A run is one coherent logical computation through measurement; its volume is peak logical qubits × Toffoli count. Their baseline is 1,457 logical qubits × 39,255,168 Toffolis = 57,194,779,776 per run, with three baseline runs and total volume T0 = 171,584,339,328.

| Configuration | Runs | Logical qubits/run | Toffolis/run | Largest run / B0 | Total volume / T0 |
|---|---:|---:|---:|---:|---:|
| Unit-orbit, full last window | 79 | 1,246 | 12,626,051 | 0.2751 (3.64× smaller) | 7.24 |
| Mixed-radix, full last window | 110 | 1,246 | 12,264,316 | 0.2672 (3.74× smaller) | 9.80 |
| Mixed-radix + root-sign last addition | 102 | 1,246 | 11,866,224 | 0.2585 (3.87× smaller) | 8.79 |

Our verifier independently reproduces the integer volume arithmetic. For the best configuration, the largest run is 14,785,315,104 logical-qubit·Toffoli units; the sum over all 102 runs is 1,508,102,140,608, or 8.789276… T0. This is a reduction in the *largest coherent run*, not in total work: the algorithm uses 102 separate runs. The best configuration uses 1,210,354,848 total Toffolis across those runs, versus 117,765,504 for the three baseline runs (10.2777× as many Toffolis in aggregate). Its total logical-qubit·Toffoli volume is 8.7893× baseline, while its largest single run is only 0.2585× baseline. The optimization trades more total work and many more runs for a smaller maximum coherent computation.

Each configuration solved 563/563 pre-registered secp256k1 end-to-end **simulated harness trials**. With zero failures, the paper reports a one-sided exact-binomial lower bound above 0.9945 before a 0.005 Monte Carlo confidence budget, for joint confidence at least 95%. This is statistical evidence about the paper's harness and certified outcome model, not a physical QPU success rate. The independent audit reproduced resource totals and statistical calculations but did not rerun the trials, circuit checks, or gate-stream replay. One smaller 128-bit root-sign trial failed after nine bad/flagged runs and stopped at its registered 2^40 classical-work cap.

The paper also proves an information bound for a linear run fixed in advance: one run reveals at most log2(1 + (|S|−1)/r) bits about a uniform key when its group register starts at a point and its label is discarded. Under the paper's assumptions and baseline window costs, splitting alone can shrink the largest run by at most 1.86× inside the stated total-volume budget (1.93× for adaptive runs). The construction gets further by reducing per-bit window costs and using a certified decoder.

### What actually saves resources

The best design uses secp256k1's six curve units (j-invariant 0) to store one table point per orbit, plus mixed-radix windows and a root-sign final addition. The paper's Table II gives these point-addition options:

| Window | Table points | Toffolis | Logical qubits |
|---|---:|---:|---:|
| Baseline unsigned 16-bit | 65,536 | 1,392,608 | 1,457 |
| Signed 16-bit on borrowed core | 32,768 | 816,538 | 1,244 |
| Unit-orbit W=8 | 10,924 | 780,001 | 1,244 |
| Unit-orbit W=9 | 43,692 | 912,269 | 1,246 |
| Mixed-radix | 19,116 | 813,221 | 1,245 |
| Root-sign last addition | 43,692 | 514,177 | 1,246 |

The unit-orbit W=8 table has 66.7% fewer entries than the signed table, but the complete window Toffoli count is only about 4.5% lower (780,001 vs. 816,538), because point-addition arithmetic dominates lookup. The paper attributes the 3.87× largest-run reduction approximately to a 2.01× borrowed point-addition core/select-swap read improvement, 1.07× window optimization, and 1.81× run splitting. The borrowed core is the largest contributor; the table compression alone does not explain the result.

The paper treats single-qubit rotations as free in its main Toffoli metric, bounds 5,600 rotations for the smallest run, and estimates about 1.5% additional T count at 10^-9 precision. Physical-level code distances, physical qubits, routing, architecture and runtime are outside its scope. The point-addition core is borrowed from an ECDSA.Fail leaderboard entry; the run certificate addresses approximate-addition failures.

**Classification:** literature resource estimate plus paper-reported simulated end-to-end trials and independent arithmetic reproduction in this repository. This repository did not rerun the trials, circuit checks, or gate-stream replay; no physical QPU execution occurred. It is a public-point secp256k1 ECDLP algorithm. Puzzle #71 currently publishes only a P2PKH HASH160 address, so this does not directly solve the address-only target or eliminate the combined reversible scalar-multiplication + HASH160 oracle needed for Grover search.

Reproduction in this repository: [scripts/shor_run_splitting_frontier.py](../scripts/shor_run_splitting_frontier.py), [tests/test_shor_run_splitting_frontier.py](../tests/test_shor_run_splitting_frontier.py), and [reports/shor_run_splitting_frontier.json](../reports/shor_run_splitting_frontier.json).


## Independent six-unit window verification (25 November 2026)

The 2026 multi-run Shor construction uses the six units of the Eisenstein integers, \(\pm1, \pm\omega, \pm\omega^2\), with \(\omega^2+\omega+1=0\). For a window width \(W\), the ring \(\mathbb{Z}[\omega]/(2^W)\) has \(4^W\) residues. The six-unit action has one zero orbit of size 1, one exceptional orbit of size 3 (the three nonzero multiples of \(2^{W-1}\)), and all remaining orbits have size 6. The exact table count is

\[
\frac{4^W-4}{6}+2.
\]

This repository now exhaustively enumerates every residue and orbit for \(W=1\) through \(9\). It reproduces **10,924** representatives at \(W=8\) (16 exponent bits) and **43,692** at \(W=9\) (18 exponent bits), exactly matching the paper. It also checks the exceptional orbit and full partition of the ring.

For secp256k1, \(p=2^{256}-2^{32}-977\equiv1\pmod3\), so the field contains a primitive cube root of unity

\[
\beta=\texttt{0x7ae96a2b657c07106e64479eac3434e99cf0497512f58995c1396c28719501ee},
\]

with \(\beta^3=1\) and \(\beta^2+\beta+1=0\). The six maps \( (x,y)\mapsto(\beta^k x,\pm y)\), \(k\in\{0,1,2\}\), preserve \(y^2=x^3+7\) and fix the point at infinity, so they are curve group automorphisms. Their group-law action was exhaustively checked on toy \(j=0\) curves over \(\mathbb F_7,\mathbb F_{13},\mathbb F_{19},\mathbb F_{31}\): all six maps were distinct and every unordered point pair preserved addition (5,400 total map/pair checks across the four toy curves).

**Important accounting distinction:** the W=8 unit-orbit table has about **66.66% fewer entries** than a signed half-table (10,924 vs. 32,768), but the paper's complete W=8 window Toffoli count falls only about **4.5%** (780,001 vs. 816,538). Point-addition arithmetic dominates the lookup, so table compression is not a proportional gate reduction. This project has verified the orbit combinatorics and the curve automorphism identity; it has not compiled a reversible QROM, rerun the paper's secp256k1 circuit checker, or executed a QPU circuit.

Reproduction: [\`scripts/unit_orbit_window.py\`](../scripts/unit_orbit_window.py), [\`tests/test_unit_orbit_window.py\`](../tests/test_unit_orbit_window.py), and [\`reports/unit_orbit_window.json\`](../reports/unit_orbit_window.json). No private-key or candidate-scalar search was performed.


The repository's independent check also derives the public GLV eigenvalue `0x5363ad4cc05c30e0a5261c028812645a122e22ea20816678df02967c1b23bd72`, which satisfies `lambda^2 + lambda + 1 = 0 (mod n)`. It verifies on the standard public generator `G` that all six coordinate maps correspond to scalar eigenvalues `±1`, `±lambda`, and `±lambda^2`. This is a fixed public group-identity check (six double-and-add comparisons), not a search for a private scalar. Because `G` generates the prime-order secp256k1 subgroup and the coordinate maps are group automorphisms, the generator identity establishes the corresponding endomorphism action on that subgroup.


## 26 November 2026 update: toy GLV decomposition and joint multiplication

The classical Gallant–Lambert–Vanstone (GLV) method uses a low-degree curve endomorphism \(\Phi\) with eigenvalue \(\lambda\) to decompose a scalar as \(k\equiv k_1+\lambda k_2\pmod q\), then compute \(kP=k_1P+k_2\Phi(P)\). The original method and later lattice-decomposition analysis are described by [Gallant, Lambert and Vanstone (CRYPTO 2001)](https://doi.org/10.1007/3-540-44647-8_11) and [Smith, *Easy scalar decompositions for efficient scalar multiplication*](https://arxiv.org/abs/1310.5250).

This repository now tests that identity on four deliberately tiny \(j=0\) prime-order curves:

| Field prime \(p\) | Curve \(b\) | Group order \(q\) | GLV eigenvalue \(\lambda\) |
|---:|---:|---:|---:|
| 7 | 3 | 13 | 9 |
| 13 | 2 | 19 | 11 |
| 31 | 3 | 43 | 36 |
| 61 | 2 | 61 | 13 |

For each curve, the experiment finds a nontrivial cube root \(\beta\), verifies \(\Phi(x,y)=(\beta x,y)\), checks \(\lambda^2+\lambda+1=0\pmod q\), and verifies the point identity for **every element** of the toy subgroup. It also compares ordinary binary multiplication with a signed Straus/Shamir joint multiplication using \(P\), \(\Phi(P)\), and one precomputed signed sum. All **136 toy group elements** pass both the decomposition identity and joint-multiplication comparison.

| Toy curve | Maximum binary scalar bits | Maximum GLV component bits | Classical group-operation reduction |
|---|---:|---:|---:|
| \(p=7, q=13\) | 4 | 2 | 11.43% |
| \(p=13, q=19\) | 5 | 2 | 21.54% |
| \(p=31, q=43\) | 6 | 2 | 33.79% |
| \(p=61, q=61\) | 6 | 3 | 35.10% |

Across all 136 elements, the pooled point-operation count falls from 4.9853 to 3.3824 operations per element (**32.15%** in this toy accounting). The GLV side charges one joint-table precomputation addition per element. It does **not** charge the arithmetic needed to compute the scalar decomposition itself, so this is a deliberately limited classical point-operation comparison—not a complete GLV performance claim.

**Quantum caveat:** classical GLV speedups do not automatically carry into Shor's algorithm. A quantum implementation would need a reversible/coherent decomposition of the exponent register, controlled joint multiplication, table generation, cleanup/uncomputation, and exact Toffoli/T/depth/ancilla accounting. That decomposition arithmetic could erase the apparent point-operation savings. This experiment is a correctness foothold for a reversible toy-circuit study, not evidence of a secp256k1 quantum-resource reduction.

Reproduction: [experiment script](../scripts/toy_glv_decomposition.py), [test suite](../tests/test_toy_glv_decomposition.py), and [generated report](../reports/toy_glv_decomposition.json).


## Reversible toy GLV QROM and Gray-adjacent row order (26 Nov 2026)

The repository now contains an explicit reversible truth-table QROM for the 61-element toy subgroup on
\(y^2=x^3+2\) over \(\mathbb F_{61}\). Its interface is

\[
|k\rangle|y\rangle|0^4\rangle
\longmapsto
|k\rangle|y\oplus\operatorname{enc}(k_1,k_2)\rangle|0^4\rangle,
\qquad k=k_1+13k_2\pmod{61}.
\]

The decomposition table is computed classically by bounded exhaustive selection on this tiny group; it is not a reversible lattice reducer. This experiment tests a 61-entry toy GLV decomposition table; it is **not** the six-unit orbit lookup used in the secp256k1 multi-run Shor paper. The circuit computes each six-bit equality predicate with four clean Toffoli ancillas, XORs the two offset-encoded signed components, uncomputes the predicate, and restores the input register. All 64 input basis states (including the three unused addresses) are checked; output-XOR behavior is tested with nonzero target data, ancillas return to zero, the inverse restores the input, and a two-branch sparse statevector check preserves both amplitudes.

**Measured from the generated gate list (toy circuit only):**

| Resource | Binary row order | Hamming-1 row order |
|---|---:|---:|
| Toffoli gates | 670 | 670 |
| Naive exact 7-T-per-Toffoli estimate | 4,690 T | 4,690 T |
| X gates for negative controls | 380 | 64 |
| Total elementary gates in this list | 1,050 | 734 |
| Logical qubits | 18 | 18 |

A deterministic Warnsdorff-style path visits all 61 valid six-bit addresses exactly once, with every adjacent pair differing in one bit. Instead of independently negating and restoring all zero input controls for every table row, the circuit carries the negative-control mask forward, flips only the bit that changes, and restores the final mask once. This reduces the X count by **83.16%** and the total elementary-gate count in this deliberately simple list by **30.10%**, while leaving the Toffoli count unchanged.

This is a concrete control-update optimization for the toy truth-table circuit, not a scalable QROM result. The reported gate list has no architecture-aware depth schedule. The 4,690-T column is only the naive arithmetic 670 × 7 estimate for exact Toffoli decompositions; it is not a compiled T count and includes no relative-phase Toffoli, circuit-wide cancellation, routing, or physical error-correction optimization. The decomposition lookup is hard-coded as a 61-row table, and no elliptic-curve point addition or scalar multiplication is included. No savings are extrapolated to secp256k1.

Implementation: `scripts/toy_glv_reversible_qrom.py`; exhaustive tests: `tests/test_toy_glv_reversible_qrom.py`; generated resource report: `reports/toy_glv_reversible_qrom.json`.


## 28 November 2026 update: reversible six-unit orbit QROM depth accounting

We built an exact reversible orbit-coded scalar-to-point lookup on the toy curve

\[
E: y^2=x^3+3 \pmod 7,
\]

whose group has prime order 13. Its public endomorphism is \(\phi(x,y)=(4x,y)\), with eigenvalue \(\lambda=9\) satisfying \(\lambda^2+\lambda+1=0\pmod{13}\). The six units act on scalars as \(t\mapsto \pm\lambda^j t\), \(j\in\{0,1,2\}\). The 13 scalars split into one zero orbit and two six-element orbits, with representatives 0, 1 and 2.

The experiment synthesizes both (a) a direct 13-entry lookup of \([t]P\), and (b) an orbit-coded circuit that reversibly maps the four-bit scalar into a representative/unit code, decodes the descriptor, loads one of three representative points, applies the controlled curve automorphism, and uncomputes all temporary data. The representative table has **76.92% fewer points** (3 rather than 13), and every valid scalar reconstructs the same toy curve point as direct scalar multiplication.

| Circuit | Stored point rows | Logical qubits | Toffolis | X | CNOT | ASAP depth |
|---|---:|---:|---:|---:|---:|---:|
| Direct scalar-to-point QROM | 13 | 12 | 91 | 28 | 0 | 105 |
| Orbit-coded lookup + unit transform | 3 | 24 | 298 | 156 | 24 | 326 |

The complete orbit-coded wrapper costs **3.27× as many Toffolis** and **3.10× the emitted-order ASAP depth** on this tiny instance. Its one-direction component Toffoli counts are 57 for canonicalization, 50 for descriptor decoding, 9 for representative lookup, and 66 for the controlled unit transform; their corresponding one-direction ASAP depths are 82, 52, 12 and 62. Canonicalization, decoding and representative lookup are each uncomputed. The depth scheduler greedily places each gate at its earliest layer after all wires it touches are free, preserves the emitted gate order, assumes all-to-all connectivity, and treats X, CNOT and primitive Toffoli as one layer. It is a valid schedule for this gate list, not an optimized, routed, or hardware depth. The result demonstrates why fewer table entries do not by themselves imply fewer gates or lower depth: orbit conversion, automorphism and cleanup costs must be included.

The circuit is exact over all 16 four-bit input encodings. All 13 valid scalars return their correct point, the three invalid encodings leave a zero output, input registers are preserved, scratch/ancillas return to zero, nonzero XOR targets work, and the inverse circuit restores every basis input. The sparse two-branch basis-map check also finds no branch collision.

**Scope distinction:** this is a deliberately small prime-order subgroup experiment, not the paper's \(\mathbb Z[\omega]/2^W\) window conversion. In particular, this toy subgroup has no size-three exceptional orbit; the paper's ring has one size-one and one size-three exceptional orbit, with all other orbits of size six. The paper uses a specialized in-place digit conversion and select-swap loads; its W=8 complete window is 780,001 Toffolis versus 816,538 for its signed-window comparison (about 4.5% lower), not the same circuit or accounting model as our toy. See [Guang et al., arXiv:2611.31585, Section III B](https://arxiv.org/abs/2611.31585).

The report and implementation are [reports/toy_six_unit_orbit_qrom.json](../reports/toy_six_unit_orbit_qrom.json) and [scripts/toy_six_unit_orbit_qrom.py](../scripts/toy_six_unit_orbit_qrom.py); exhaustive tests are in [tests/test_toy_six_unit_orbit_qrom.py](../tests/test_toy_six_unit_orbit_qrom.py). These are reversible logical gate-list simulations, not a compiled architecture-aware circuit, physical QPU result, Shor run, or secp256k1 estimate. The naive 7-T-per-Toffoli figure is not a compiled T count. No secp256k1 scalar values were enumerated and no QPU job was submitted.


## 27 November 2026 update: cat-qubit physical-layer Shor resource estimate

Pappalardo et al., [Shor's algorithm compiled on cat qubits: 22,593 qubits for RSA-2048 in 3.14 days](https://eprint.iacr.org/2026/2665) (IACR ePrint 2026/2665; [arXiv:2610.37839](https://arxiv.org/abs/2610.37839), updated 19 November), give an architecture-specific physical-layer estimate for superconducting cat qubits. The abstract reports:

- **secp256k1 ECDLP:** at most about **30,000 physical cat qubits** and about **1 hour** using the balanced LDPC-cat architecture.
- **RSA-2048:** **22,593 cat qubits** and **3.14 days**; this is the configuration the paper compiles in full down to physical layout/schedule.
- **FFDLP-512:** about **6,700 cat qubits** and **21 minutes**, proposed as an intermediate benchmark using related arithmetic routines.

The headline assumptions are a 1 microsecond error-correction cycle, 10 microsecond reaction time, circuit-level phase-flip probability \(p_Z=5\times10^{-4}\), and negligible bit flips. The approximately 100-year bit-flip time is the RSA-2048 requirement; Table 31 gives 16.9 years for the secp256k1 ECDLP estimate. The authors describe an extra distance-3 bit-flip-protection layer that can tolerate a bit-flip time around one hour for RSA-2048, at an estimated cost of roughly 45,000 cat qubits; that alternative should not be silently applied to the ECDLP figure.

**Compilation boundary:** the paper's RSA-2048 instance is the one compiled fully at the physical layer. The secp256k1 and FFDLP estimates reuse compiled operations and are presented as upper-bound/resource estimates, not as equally complete end-to-end physical schedules. These are architecture/resource estimates, not QPU demonstrations. The paper's noise model and hardware assumptions are highly specific to cat-qubit architectures; its physical-qubit/runtime figures cannot be directly ranked against IonQ trapped-ion or transmon estimates without reconciling code, noise, decoder, and compilation assumptions.

**Puzzle #71 boundary:** Shor's ECDLP estimate assumes a public secp256k1 curve point \(Q=dG\). Puzzle #71 publishes a P2PKH HASH160 address, not that point. The cat-qubit estimate therefore advances the public-key ECDLP resource frontier but does not provide a HASH160 preimage oracle or solve the address-only puzzle.

This is a theoretical/compiled resource estimate. No cat-qubit machine executed the reported secp256k1 circuit, and no private scalar or Puzzle #71 candidate was searched.


**Cat-qubit ECDLP bit-flip precision (27 November 2026):** The secp256k1 row in Table 31 gives a 16.9-year minimum idle bit-flip time (maximum probability about \\(9.39\\times10^{-16}\\) per physical qubit per 1-µs cycle), not the approximately 101-year RSA-2048 requirement. The ECDLP row is 29,588 cat qubits, 60 minutes rounded per shot, 1.03 expected shots and 61.8 expected minutes. The additional distance-3 layer estimate of roughly 45,000 qubits for a one-hour bit-flip time is for RSA-2048 only and is not transferred to ECDLP. See [the reproducible ECDLP accounting report](../reports/cat_qubit_ecdlp_frontier.json).


## Toy Shor discrete-log Fourier-sampling experiment (28 November 2026)

The repository now includes an exact, ideal Fourier-sampling simulation for a small discrete logarithm in the multiplicative subgroup of \(\mathbb{F}_{17}^{*}\):

- Public toy group: modulus \(p=17\), base \(g=3\), order \(r=16\), and public target \(y=5\). A fixed known toy logarithm \(x=5\) is used only as a correctness oracle: \(3^5\equiv5\pmod{17}\).
- The two-register function is \(f(a,b)=g^a y^{-b}\bmod p\). The simulator samples an output-register measurement, enumerates the corresponding input coset, and applies two separable dense numerical QFTs.
- The exponent-register size is \(Q=256=(p-1)^2\), eight qubits per exponent register. The measured output register requires five bits, so the modeled state registers total 21 qubits. Since the public group-order bound is 16 and every possible subgroup order divides 16, the chosen Q is divisible by the actual order and the ideal Fourier peaks are exact.
- For the recorded seeded run, the measured output is 14 and the coset contains 4,096 of the 65,536 input pairs. The QFT probability mass is 1.0 and is concentrated on 16 peaks \((u,v)=(16j,-80j\bmod256)\), each with probability 1/16.
- Eight Fourier samples include three with \(\gcd(j,16)=1\). Modular inversion recovers the toy logarithm 5, and the independent classical check verifies \(3^5\bmod17=5\). No candidate scan is used.

**Classification and boundary:** this is a multiplicative-group toy DLP, not elliptic-curve ECDLP. The modular-exponentiation oracle is evaluated classically to construct the measured coset; no reversible oracle circuit is synthesized or resource-counted. The QFT is an exact numerical DFT, not a gate-level circuit or noisy QPU run. The 21-qubit figure is a register-width count, not a compiled circuit resource estimate. The experiment validates the period lattice and modular-inverse post-processing only; it does not solve Puzzle #71 or establish a cryptographic-scale Shor implementation. See [the reproducible script](../scripts/toy_shor_dlp.py), [tests](../tests/test_toy_shor_dlp.py), and [machine-readable report](../reports/toy_shor_dlp.json).


### Companion reversible modular-exponentiation oracle (28 November 2026)

A separate circuit synthesizer now implements the oracle as an in-place group multiplication:

\[
|a,b,z\rangle\longmapsto |a,b,z\cdot 3^a\cdot 5^{-b}\bmod17\rangle.
\]

It decomposes eight controlled constant multipliers (four low bits for each exponent register) into reversible six-bit permutations. The high exponent bits are identities because the base order is 16. Invalid five-bit output encodings are left fixed, making each controlled multiplier a permutation on all 64 control/data basis states.

**Counted from the generated primitive-gate list (not a physical benchmark):**

| Resource | Count |
|---|---:|
| State registers | 21 qubits |
| Clean decomposition ancillas | 3 qubits |
| Total logical qubits | **24** |
| X gates | 1,888 |
| CNOT gates | 0 |
| Toffoli gates | 2,226 |
| Total listed gates | **4,114** |
| Greedy ASAP depth, all-to-all, primitive Toffoli | **2,454 layers** |
| Naive 7-T-per-Toffoli estimate | 15,582 T |

Verification covers all 256 distinct low-four-bit exponent pairs, all 64 basis states of each controlled multiplier, inverse application restoring every tested input, clean ancillas, and a non-|1> valid output-register test confirming this is in-place multiplication rather than an XOR lookup.

**Resource boundary:** Toffoli remains a primitive gate; 15,582 T is only a naive decomposition estimate. The reported 2,454-layer depth is a greedy earliest-start schedule preserving the emitted gate order under all-to-all connectivity, with each Toffoli counted as one layer; it is an upper bound for this ordering, not a routed or hardware depth. No connectivity constraints, routing, optimized Clifford+T synthesis, noise, or physical execution are included. This is the modular-exponentiation oracle only: it has not yet been joined to state preparation, the two QFTs, measurement, and classical recovery as one circuit. It is still a toy multiplicative-group DLP, not elliptic-curve ECDLP or a Puzzle #71 oracle.

See [the synthesizer](../scripts/toy_shor_reversible_oracle.py), [five regression tests](../tests/test_toy_shor_reversible_oracle.py), and [the machine-readable gate report](../reports/toy_shor_reversible_oracle.json).


## Faithful Eisenstein-ring unit-orbit QROM on toy j=0 curves (29 November 2026)

The new [reproducible report](../reports/toy_eisenstein_ring_qrom.json) implements the unit-orbit residue rule from Appendix D of [arXiv:2611.31585](https://arxiv.org/abs/2611.31585) at \(W=2\) and \(W=3\). It now includes both a lexicographic orbit encoding and the paper's valuation/bit-pair canonicalization rule.

The ring is \(\mathbb Z[\omega]/2^W\), with \(\omega^2+\omega+1=0\). The exhaustive orbit counts are:

| Width \(W\) | Residues \(4^W\) | Size-1 orbits | Size-3 orbits | Size-6 orbits | Table points |
|---:|---:|---:|---:|---:|---:|
| 2 | 16 | 1 | 1 | 2 | 4 |
| 3 | 64 | 1 | 1 | 10 | 12 |

The table is 50% smaller than a signed half-table at \(W=2\) (4 vs 8 points) and 62.5% smaller at \(W=3\) (12 vs 32). This verifies the exceptional zero and size-three orbit structure, not the full secp256k1 window.

Two small prime-order \(j=0\) curves make the unit action exact:

- \(W=2\): \(y^2=x^3+2\) over \(\mathbb F_{13}\), group order 19, \(\beta=3\), \(\lambda=11\), generator \((1,4)\).
- \(W=3\): \(y^2=x^3+2\) over \(\mathbb F_{67}\), group order 73, \(\beta=37\), \(\lambda=8\), generator \((2,12)\).

For both curves, the experiment exhaustively checks all six identities \((x,y)\mapsto(\beta^j x,(-1)^s y)\) against scalar multiplication by \((-1)^s\lambda^j\). It chooses minimum-norm lifts for every nonzero residue and uses \(2^W\) for the zero class, so the table never loads the identity.

### Direct versus orbit-coded circuits

The current coherent-ANF valuation circuit is exact and fully uncomputed, but it is **not cheaper than the direct toy QROM**:

| Width | Direct Toffoli / qubits / ASAP depth | Valuation orbit Toffoli / qubits / ASAP depth | Orbit/direct Toffoli factor |
|---:|---:|---:|---:|
| 2 | 260 / 16 / 274 | 620 / 31 / 603 | 2.38× |
| 3 | 3,447 / 27 / 3,497 | 12,544 / 50 / 12,482 | 3.64× |

The valuation circuit's one-direction components are 60 and 543 Toffolis for canonicalization, 55 and 657 for representative lookup, and 390 and 10,144 for the controlled curve-unit transform at \(W=2\) and \(W=3\), respectively. The unit transform dominates the unoptimized coherent implementation.

The lexicographic alternative is more expensive still: 692 Toffolis at \(W=2\), and 15,930 at \(W=3\). The valuation/bit-pair mapping reduces the synthesis overhead, but the Boolean-ANF unit transform remains the main bottleneck.

**Critical comparison boundary:** the paper reports 340 Toffolis for both directions of an *in-place* conversion between the window residue and \((x'',s,j)\), using three extra qubits. This repository's valuation map follows the paper's residue-level rule, but computes the canonical residue and unit descriptor into fresh registers using truth-table ANF, then uncomputes them. It does not reproduce the paper's optimized in-place 340-Toffoli network. The paper's point-unit operation uses forward ripples with measured carries and a deferred phase oracle; this repository instead uses a fully coherent ANF network. Those implementations are not resource-equivalent.

All reported depths are greedy earliest-start schedules preserving emitted gate order, with all-to-all connectivity and primitive Toffoli as one layer. The Toffoli counts are logical gate-list counts; \(7T\) per Toffoli is only a naive upper estimate. No routing, optimized Clifford+T synthesis, point-addition accumulator, semiclassical QFT, phase correction, or physical QPU execution is included.

Verification exhaustively covers all 16 and 64 ring residues, direct and orbit-coded output points, inverse restoration, nonzero XOR targets, clean scratch registers, and the six unit automorphisms. The sparse branch check is a reversible basis-permutation check, not a noisy or physical superposition experiment.

**Next engineering target:** replace the coherent truth-table unit transform with the paper's \(x_T,\beta x_T\) construction, using \(\beta^2x_T=-x_T-\beta x_T\), then implement the measured-carry/phase-correction path. Separately, replace the fresh-register ANF canonicalizer with the paper's in-place 3-ancilla network. Only after those components are exhaustively verified should their counts be compared with the paper's \(W=8,9\) results.


## Pre-expanded Eisenstein unit-orbit QROM (29 November 2026)

A second reversible implementation tests a different tradeoff: keep one canonical representative per unit orbit, but precompute five payloads in the QROM table—\(x_T\), \(\beta x_T\), \(\beta^2x_T\), \(y_T\), and \(-y_T\). A compact representative index addresses the table, and a small controlled-X network selects the unit image. This avoids the large coherent-ANF unit-transform network in the earlier toy circuit.

The exhaustive W=2 and W=3 experiment reports:

| W | Direct Toffoli / qubits / ASAP depth | Previous coherent-ANF orbit | Pre-expanded orbit |
|---:|---:|---:|---:|
| 2 | 260 / 16 / 274 | 620 / 31 / 603 | **264 / 41 / 203** |
| 3 | 3,447 / 27 / 3,497 | 12,544 / 50 / 12,482 | **3,401 / 69 / 3,416** |

The pre-expanded construction reduces Toffoli count relative to the previous orbit-coded implementation by 57.4% at W=2 and 72.9% at W=3. At W=3 it is 46 Toffolis below direct lookup; at W=2 it is four Toffolis above direct lookup. The unit-orbit table still has only 4 of 16 or 12 of 64 representatives, but the payload width is five coordinate registers.

**The space tradeoff dominates the logical volume proxy.** The pre-expanded circuit uses 41 versus 16 logical qubits at W=2 and 69 versus 27 at W=3. Its logical Toffoli-qubit volume is approximately 2.60× and 2.52× the direct circuit, respectively. Thus this is a substantial Toffoli reduction against the earlier ANF orbit circuit, but it is not a net resource win over direct lookup under the simple qubits-times-Toffoli metric.

The new implementation is an independent reversible construction, not the paper's forward-ripple measured-carry unit gadget. It also retains a fresh-register truth-table canonicalizer rather than reproducing the paper's in-place 3-ancilla, 340-Toffoli conversion. The reported depths are greedy emitted-order ASAP bounds with all-to-all connectivity and primitive Toffoli cost one; they are not optimized or routed depths. No point-addition core, QFT, phase-correction layer, fault-tolerant synthesis, or physical QPU execution is included.

The code exhaustively verifies all 16 and 64 ring residues, arbitrary XOR targets, inverse restoration, clean descriptor/payload/ancilla registers, and a three-branch basis permutation. See [the synthesizer](../scripts/toy_eisenstein_preexpanded_qrom.py), [seven regression tests](../tests/test_toy_eisenstein_preexpanded_qrom.py), and [the generated resource report](../reports/toy_eisenstein_preexpanded_qrom.json).

**Next engineering target:** port the paper's actual pair-based \(x_T,\beta x_T\) arithmetic with forward-ripple measured carries and deferred phase correction. The pre-expanded lookup gives a useful upper-bound alternative against which that arithmetic implementation can be compared, but it does not substitute for it.


## Reference implementation details: what the six-unit paper actually compiles

A source-level recheck of Section V.2 and Appendix D of [arXiv:2611.31585](https://arxiv.org/abs/2611.31585) and its [public circuit implementation](https://github.com/a85tract/secp256k1-shor-runs) clarifies the architecture that the toy experiments must eventually reproduce:

1. The residue conversion is **in place**: the \(2W\)-bit ring residue is transformed to \((x'',s,j)\), then restored. The paper reports **340 Toffoli gates for both directions together** and three extra qubits per window. This is not 340 gates per direction.
2. The representative table loads \(x_T\) and \(\beta x_T\) (along with the point's \(y_T\) payload at the point-addition read sites). It does not store all three \(x\)-unit images.
3. The selected \(x\)-image is formed by the sequence
   \[
   \operatorname{cswap}_{j_0}(D_x,D_\beta),\quad
   D_\beta\leftarrow D_\beta+D_x\pmod p,\quad
   D_\beta\leftarrow-D_\beta\pmod p,\quad
   \operatorname{cswap}_{j_1}(D_x,D_\beta).
   \]
   Since \(\beta^2=-1-\beta\) in the endomorphism ring, the arithmetic produces \(\beta^2x_T\) without a third table payload. The sign bit controls \(y_T\mapsto-y_T\).
4. The arithmetic uses forward-ripple carries and measurement-based uncomputation with conditional phase corrections. A purely coherent ANF truth-table circuit is not a faithful resource model for this construction.

At \(W=9\), the paper's table contains 43,692 representatives rather than 262,144 residues; the unit-orbit window covers 18 exponent bits. The reported full unit-orbit run totals 12,626,051 Toffoli gates and peaks at 1,246 qubits. Its window point-addition cost includes a 726,000-Toffoli executed-core cap; the paper's full run count also includes the first lookup, five \(W=9\) windows, nine \(W=8\) windows, digit-register costs, and a last addition. The paper reports 563/563 successful 256-bit harness trials. These are compiled/resource and simulation/harness results, not a physical QPU demonstration.

The structured in-place converter is now reproduced as a separate phase-aware toy circuit; see the 1 December result below. The pre-expanded toy QROM remains a useful five-payload alternative, but it is not the paper's two-\(x\)-register arithmetic, measurement-aware QROM, or point-addition core. The remaining arithmetic milestone is the reference **cswap/modular-add/modular-negate** sequence and controlled y-negation, followed by the digit-dependent phase oracle.


## Structured in-place Eisenstein conversion reproduction (1 December 2026)

The new [structured conversion report](../reports/toy_eisenstein_structured_conversion.json) ports the paper's Appendix D valuation/bit-pair converter into a measurement-aware bit-sliced simulator. Unlike the generic permutation baseline above, it performs the residue conversion in place and erases the descriptor in reverse.

| W | Exhaustive residues | Forward Toffoli | Both directions | Standalone peak qubits |
|---:|---:|---:|---:|---:|
| 2 | 16 | 24 | **48** | 12 |
| 3 | 64 | 44 | **88** | 18 |
| 4 | resource-only | 65 | 130 | 24 |
| 5 | resource-only | 86 | 172 | 30 |
| 6 | resource-only | 107 | 214 | 36 |
| 7 | resource-only | 128 | 256 | 42 |
| 8 | resource-only | 149 | 298 | 48 |
| 9 | resource-only | 170 | **340** | 54 |

The W=9 count matches the paper's **340 Toffoli gates for both directions together**. W=2 and W=3 exhaustively test every residue under forced-zero, forced-one and eight seeded common X-measurement sequences. Each branch checks the exact descriptor map, absence of input-dependent phase, inverse restoration and clean ancillas. W=4 through W=9 are resource-only zero-input round trips; they are not exhaustive residue checks.

The simulator shares each measurement outcome across all basis lanes and tracks phase masks. It therefore checks coherent relative-phase behavior for the sampled measurement branches, but it is not a general amplitude/statevector simulator and does not model noise or hardware.

The three persistent descriptor qubits are counted separately from the temporary carry workspace. The isolated converter's peak reaches 54 qubits at W=9 because its local ripple workspace is included. This does not reproduce the paper's integrated point-addition-core peak accounting or prove that only three total additional live qubits are needed in a standalone implementation.

The generic permutation baseline used 1,404 Toffolis at W=2 and 15,106 at W=3 for both directions; the structured implementation uses 48 and 88. This is a large improvement for the conversion component, not a full window or point-addition result.

See the implementation, six regression tests, and the detailed method note in docs/structured-eisenstein-conversion.md.

**Next target:** the paper's forward-only select_mcarry carry schedule is now ported and its deferred phase function is validated as a truth-table mask. The remaining optimization is to synthesize that function as the paper's reversible QROM/unary-iteration phase oracle. No QPU job or Puzzle #71 candidate search is authorized or required for this toy milestone.


## Reversible pair-based unit selection and controlled y-negation (1 December 2026)

The new [pair-selection report](../reports/toy_eisenstein_pair_selection.json) compiles the paper's two-register identity into a reversible small-field circuit:

\[
\operatorname{cswap}_{j_0}(A,B),\quad
B\leftarrow B+A\pmod p,\quad
B\leftarrow-B\pmod p,\quad
\operatorname{cswap}_{j_1}(A,B).
\]

It also implements controlled \(y\mapsto-y\pmod p\) for the sign bit. The modular adder and negator use ripple carries, X-basis measurement of temporary carry/AND wires, and conditional CZ feed-forward. The inverse uses the same middle affine map because \(B\mapsto-A-B\) is an involution for fixed \(A\).

| Toy field | All modular-add pairs | Pair-selection cases | Pair forward Toffoli | Pair + inverse Toffoli | Controlled y-negation Toffoli |
|---|---:|---:|---:|---:|---:|
| \(\mathbb F_{13}\), \(\beta=3\) | 169 | 39 | 31 | 62 | 10 |
| \(\mathbb F_{67}\), \(\beta=37\) | 4,489 | 201 | 57 | 114 | 18 |

For both fields, every modular-add input pair, every \(x_T\) and unit power, and every y-coordinate/sign combination is checked under forced-zero, forced-one, and eight seeded common measurement sequences. The phase-aware simulator verifies exact outputs, no input-dependent relative phase, inverse restoration, unchanged unit controls, and clean ancillas.

This is a **reference reversible arithmetic construction**, not the paper's optimized forward-only select_mcarry gadget. The paper's gadget uses a specialized measured-carry schedule and a deferred digit phase oracle. The counts above therefore must not be substituted for the paper's optimized point-addition resource counts.

The implementation is limited to the toy fields \(\mathbb F_{13}\) and \(\mathbb F_{67}\). It is not a 256-bit secp256k1 field circuit, QROM, point-addition accumulator, full Shor run, or physical QPU result. See the implementation, regression tests, and detailed [pair-selection method note](pair-selection-arithmetic.md).

### Forward-only measured-carry port

The same pair-selection script now ports the paper's forward-only select_mcarry schedule. It measures carries after their last use, retains six phase records, and uses a constant number of live carry ancillas. A direct truth-table phase-mask simulator evaluates the six deferred phase functions for each toy address/unit lane.

| Toy field | Reference forward Toffoli | Forward-only select_mcarry | X measurements | Phase records | Peak live qubits |
|---|---:|---:|---:|---:|---:|
| \(\mathbb F_{13}\) | 31 | **26** | 22 | 6 | 14 |
| \(\mathbb F_{67}\) | 57 | **47** | 37 | 6 | 20 |

Both multipliers 1 and 3 are tested for every table address and unit power under forced-zero, forced-one, and eight seeded common measurement sequences. The output pair matches the classical rule modulo p; after applying the deferred phase mask, every tested branch has no input-dependent relative phase and all temporary ancillas are clean.

The deferred phase was first synthesized as a generic split-unary QROM-style phase oracle over a one-coordinate toy key. That remains a useful independent reference, but it is not the paper's specialized canonical-residue tree.

The paper-specific Appendix D tree is now integrated with the in-place conversion and measured-carry unit selection. The generated report exhaustively checks all raw residues and ten common measurement branches at W=2/W=3:

| Width | Raw residues | Canonical reps | Conversion forward / inverse | select_mcarry | Paper phase oracle | Combined Toffoli | Combined peak live qubits |
|---|---:|---:|---:|---:|---:|---:|---:|
| W=2 | 16 | 4 | 24 / 24 | 26 | **16** | **90** | 21 |
| W=3 | 64 | 12 | 44 / 44 | 47 | **32** | **167** | 32 |

All conversion maps, unit selections, phase corrections, and inverse restorations pass; all temporary ancillas are clean. The phase oracle uses 2/4 one-hot qubits at these widths. This is still a toy finite-field payload model, not a secp256k1 point table or full point-addition circuit.

## Integrated QROM / accumulator attempt — blocked (2 December 2026)

The first end-to-end toy integration is present in [toy_eisenstein_point_accumulator.py](../scripts/toy_eisenstein_point_accumulator.py) with five regression tests, but it is **not a passing result** and no successful resource report was generated. Both the research and offline workflows on commit `350df3e8db2b758e0594724da5adc4427c247632` failed in the integrated accumulator test:

- [Research run 46742596952](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/46742596952)
- [Offline run 46742596909](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/46742596909)

The failure is specifically in the deferred measurement-phase correction, not in the tested classical data map or scratch cleanup. The failing cases report `deferred_phase_removed=false` and `all_final_phases_global=false`. For the recorded failing branches, the phase-aware simulator agrees with the carry-record truth table immediately after `select_mcarry`, then disagrees after X-measuring the residual `Db` register. Group arithmetic does not change that discrepancy. Later `Dx`/y payload measurements add further phase differences. The reported QROM scratch registers and group payloads are clean, and the live-qubit count returns to the persistent input registers.

This is a hard correctness blocker: the integrated circuit must not be described as a successful measurement-uncomputed QROM or used for resource extrapolation until every branch passes. The current model still uses a reversible toy group-index accumulator; its affine point-addition check is classical, not a reversible affine point-addition circuit.

A follow-up diagnostic commit, [5373a59](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/commit/5373a59a48af5584b785ee40b6bf6178b1435fe2), adds raw `Db` mismatch counts/examples to the failure payload so the next test run can distinguish a wrong measured-register representation from a phase-record/oracle mapping error. That diagnostic change has not yet been validated by a new Actions run. The next debugging step is to expose the actual and expected raw `Db` values per canonical representative/unit/sign, then separately audit raw `Dx` and `y` values before changing the phase tree. Do not weaken the phase assertions or suppress the failing branches.

## 2026-12-06 version and correctness audit

The versioned **arXiv:2607.13816v3** record (revised 5 September 2026) is the appropriate citation for the current Luo et al. figures: **835 logical qubits**, overall ECDLP Toffoli complexity `1056 n^3/log2(n) + O(n^2)`, modular inversion `229 n^2 + O(n log n)` Toffolis at `2n + 6 floor(log2 n) + O(1)` logical qubits, and one affine point-addition upper bound of `1051 n^2 + O(n log n)` Toffolis. Its concrete secp256k1 estimate is **2^30.88 (~1.98 billion) Toffolis** (PDF Table 2 and Section 6.4). Older v2 summaries carry different coefficients (1008 and 217) and a different concrete count; cached unversioned HTML can also display stale values. The prior table row's `2^30.63 (~1.27B)` was incorrect both as a version citation and as a decimal conversion; this entry replaces it with the v3 PDF's `2^30.88 (~1.98B)`. [Versioned v3 record](https://arxiv.org/abs/2607.13816v3); [versioned v3 PDF](https://arxiv.org/pdf/2607.13816v3).

The September 2026 record-and-replay point-addition paper (arXiv:2609.28882) reports a separate targeted repair at 1,419 qubits and 1,356,324.32985 mean executed Toffolis, with zero observed failures in 100,000 fresh inputs. The authors also retain supported-input counterexamples: six point pairs fail all 48 tested output lanes; exact denominator walks need 1,135 and 1,239 rounds, exceeding the 768-round schedule; a denominator-1 case violates the intermediate-width margin. The paper explicitly says the sample does not establish all-input correctness. [Technical paper](https://arxiv.org/abs/2609.28882); [evidence release v1.4.0](https://github.com/jieyilong/ecdsafail-circuit-evidence/releases/tag/v1.4.0).

This distinction matters for interpreting the local toy work: our F17 reversible adder and multiplier are gate-level arithmetic baselines, but the affine-output oracle remains a precomputed lookup and the integrated Eisenstein accumulator remains a cyclic group-index representation. Neither is yet a reversible affine point-addition arithmetic circuit. See [the implementation-gap and milestone report](affine-point-addition-implementation-gap-2026-12-06.md).
