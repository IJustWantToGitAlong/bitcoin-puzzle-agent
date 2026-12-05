# External research audit — 5 December 2026

## Executive result

No source reviewed in this audit demonstrates a practical shortcut for recovering Bitcoin Puzzle #71's private key. The target remains an address-only P2PKH target in the interval `[2^70, 2^71-1]`. The address exposes HASH160, not the secp256k1 public point needed by ordinary elliptic-curve discrete-log algorithms.

The highest-value new research lead is not another generic GPU kernel: it is a tightly evidenced investigation of the original deterministic-wallet source sequence and the creator's unknown masking transform. This is only a lead. No historical generator examined so far is linked to the puzzle by primary evidence.

## Findings that change our priorities

### 1. New conditional classical ECDLP papers: important to track, not a #71 solution

- Shuchang Liu, Bingsheng Zhang and Kui Ren, *A Deterministic Subexponential-time Algorithm for the Discrete Logarithm Problem*, IACR ePrint 2026/3020 (submitted 24 November, updated 3 December 2026): https://eprint.iacr.org/2026/3020
- The paper claims a deterministic subexponential algorithm for prime-order elliptic-curve DLP and prime-field DLP, **conditional** on OpenAI's Boolean tensor-contraction construction. It is a preprint, not a peer-reviewed result.
- The required input is a curve, generator P and public point Q, with the goal of finding x such that [x]P=Q. Puzzle #71 supplies a HASH160 commitment, not Q. Therefore even a valid ECDLP breakthrough would not directly solve #71.
- A public claim-by-claim research repository tracks the conditional premise and concrete feasibility: https://github.com/rohanarun/subexponential-ecdl-hillclimb
- That repository reports 9 tested claims, 8 open, 2 conditional, 1 assumed and 1 not claimed. It also reports a crossover estimate requiring field bit-length above about 2^193 before its generic Gaussian-elimination bound beats Pollard rho. Treat this as the repository authors' analysis, not an independently certified lower bound.
- OpenAI's related preprint source: https://github.com/openai/math/tree/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026

**Research action:** monitor independent proofs, executable algorithms, explicit constants and realistic 256-bit benchmarks. Do not redirect the #71 project to this paper unless someone supplies a verified route from HASH160 to the required public point or a new address-only algorithm.

### 2. Quantum resource estimates are not available attacks

Google Quantum AI / PRX Quantum, *Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations*, published 21 August 2026: https://doi.org/10.1103/j3xf-bw18

The paper gives resource estimates for Shor's algorithm against secp256k1 ECDLP (roughly 1,200–1,450 logical qubits and tens of millions of Toffoli gates, depending on the design). This is important cryptographic risk research, not evidence that a current machine can execute the attack. More importantly for this project, Shor requires the public curve point Q. #71 is address-only.

The recent 5 December 2026 social-media claims that AI had made classical computers equivalent to quantum computers were denied by OpenAI researchers; reporting also quotes Anthropic leadership as saying the underlying mathematical weaknesses were not new and not an immediate public threat. Sources: https://www.coindesk.com/markets/2026/12/05/bitcoin-rebounds-to-usd44-600-as-openai-anthropic-downplay-encryption-threat and https://news.bitcoin.com/security/openai-denies-martin-shkreli-claim-of-bitcoin-breaking-math/

### 3. Independent #71 research repositories: strongest reusable negative results

- https://github.com/ufodia/bitcoin-puzzle-research
  - Publishes reproducible scripts and reports on 83 solved keys, roughly 70,000 statistical/hypothesis tests, candidate generator families, GPU measurements and algorithmic dead ends.
  - Its reported tests find no reliable key-position predictor and no verified shortcut for an address-only target. Its GPU figures are the author's measurements and should be rerun on our own hardware before adoption.
  - Useful reports: `docs/01-solved-keys-and-skip-rules.md`, `docs/02-generator-and-structure-search.md`, `docs/03-algorithmic-dead-ends.md`, `docs/05-gpu-measurements.md`.
- https://github.com/pscamillo/bitcoin-puzzle-research
  - Records failed statistical fingerprinting, endomorphism canonicalization, cheap-second-point and distinguished-point ideas. The implementation history is useful for avoiding repeated GPU-kangaroo mistakes, although kangaroo itself is not applicable to #71 without Q.
- https://github.com/lutfiEmre/bitcoin-puzzle-71-research
  - The historical dossier explicitly separates the source sequence K[i], the unknown mask T, puzzle scalar P[i], and address A[i].
  - Its pre-2015 generator census lists historically plausible families (Casascius BAU C1/C2, Electrum 1.x, Armory HD, BIP32, gmaxwell Type-1/Type-2 and custom indexed SHA). These are candidates based on historical availability and wording only; the repo explicitly records no link from any one family to Puzzle #71.
  - The most important correction: compressed output addresses constrain P[i] to A[i]; they do not rule out Electrum or Armory as upstream K[i] sources if a separate transform T was applied.
  - Reopen this line only with primary evidence: creator-linked wallet backup, MPK/xpub/chain code, exact dated mask source, authenticated technical creator message, or a pre-existing artifact linking generator and seed material to the puzzle.

### 4. Other AI systems have not reported a verified solve

- Bombe: https://github.com/bombebreaks/bombe
  - Uses an Anthropic model to propose one constrained CUDA-kernel change per day. A harness keeps changes only after build, self-test and a measured improvement of at least 2%.
  - This is automated constant-factor engineering, not a demonstrated new cryptanalytic algorithm. The repository's RTX 5090 test reports about 4.06 billion candidate keys/s and estimates thousands of GPU-years for full #71 coverage. Its operation depends on rented GPU time and paid model/API usage, so it is not a free workflow for this project.
  - Its public logs and test harness are useful examples of how to audit GPU claims and protect correctness.
- A separate 50-workstream AI investigation reports no solution, no paid compute and only a small number of real-target candidate checks. It explicitly says that it did not measure a GPU or FPGA search and flags conflicting pool/GPU estimates. Report: https://imd-explorer.up.railway.app/jobs/1cf17389-43bb-405d-8303-e9e5b715d1d5
- AI-generated pattern claims, “golden regions,” neural predictors or wallet-seed guesses should not be accepted without blind, held-out tests and a planted-signal control.

### 5. GPU software and performance claims

Relevant repositories found:
- https://github.com/keymole/btcmole — claims >9.5 billion keys/s on an RTX 5090; this is an author claim and was not independently benchmarked in this audit.
- https://github.com/Daniel-Wu-1/bitcoin-puzzle-gpu — CUDA address scanner with shuffled, random and sequential traversal.
- https://github.com/hevnsnt/collider — CUDA/Metal solver with address-only brute-force mode and Pollard kangaroo for revealed-public-key targets; do not confuse those two modes.
- https://github.com/bombebreaks/bombe — auditable Rust/CUDA search and block ledger.
- https://github.com/roadhero/Bitcoin-Puzzle-Info — tool and puzzle status index.

The live pool page on 5 December 2026 showed #71 still scanning, about 1.0675% of its ranges marked complete, and a full-space horizon on the order of centuries at the displayed pool rate: https://btcpuzzle.info/puzzles/71. Live values fluctuate. Pool progress is not an individual solver's probability of winning, and reported aggregate rates should not be treated as independently measured per-device throughput.

Performance rule for our project: use paired A/B benchmarks on the same machine, compiler, clock/power conditions and test vector; verify every candidate path against a trusted CPU implementation; report keys/s, energy, temperature, wall-clock duty cycle and exact code commit. Do not use a vendor headline rate as a planning input.

## What this means for our project

### Track A — highest potential for an actual shortcut: historical source and mask evidence

1. Preserve the creator's 27 April 2017 statement as a lead, not authenticated proof of identity or implementation.
2. Search dated pre-15 January 2015 source archives and release artifacts for exact deterministic-wallet formulas and test vectors.
3. For each family, pin formula, serialization, index origin, change-chain setting, seed derivation, and output vector.
4. Keep the mask T unknown. Do not run passphrase/seed cascades or broad candidate hunts without a primary-source reason.
5. Only compare a candidate family against puzzle outputs after a complete reproducible mapping K[i] -> T -> P[i] -> compressed public key -> HASH160 is specified.

### Track B — address-only algorithm and GPU correctness

1. Keep the address-only distinction explicit: no Q means Pollard kangaroo, rho and BSGS are not the right algorithms for #71.
2. Continue studying exact secp256k1 +G stepping, batch inversion, compressed serialization and HASH160 in an address scanner; these can improve constants but do not change the 2^70 search exponent.
3. Benchmark only on hardware already owned or explicitly free. No rentals, cloud jobs, subscriptions or paid API spend without the user's approval.
4. Keep a CPU oracle, planted-key tests, exact interval coverage, duplicate detection and resumable range accounting.

### Track C — quantum arithmetic as a long-term research track

The F17 reversible arithmetic work is useful circuit-engineering practice. It is not yet a secp256k1 point-addition circuit, a complete Shor circuit, or an address-only Grover oracle. Do not describe it as a near-term route to the prize. A future quantum route for #71 would need a reversible candidate-to-HASH160 oracle; merely implementing Shor's public-point ECDLP is insufficient.

## Decision

**Do not spend the next research cycle on more toy-curve gates or speculative pattern scans.** First build a source-evidence matrix for the pre-2015 deterministic generator families and the unknown transform T, with exact test vectors and primary-source links. In parallel, retain the current arithmetic work as a separate educational engineering track and benchmark any address-scanner optimization only on free, owned hardware.

No key was found in this audit. No private keys, seeds or spend transactions were generated or submitted.
