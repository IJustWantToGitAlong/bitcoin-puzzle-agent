# Third-party research audit: December 2026 archive

Date reviewed: 5 December 2026  
Repository: https://github.com/TanakoToshiro/bitcoin-puzzle-research  
Latest archive update: 3 December 2026

## Executive result

This is a substantial new documentation archive covering historical wallet generators, PRNG recovery, signatures, key-position statistics, masking transformations and transaction construction. Its own summary reports no new private key, previously unknown key bit, or practical reduction in the search for an unsolved puzzle.

The archive is documentation-only: it does not include a complete executable research environment, full checkpoints, or all original source trees. English historical reports are machine translations; the Russian reports are the reference when wording is ambiguous. The conclusions below were checked against the Russian source for the key transformation and signature-position reports.

## Findings relevant to Puzzle #71

### 1. Masking transformations remain underdetermined

The MAP-01 study defines 32 candidate transformations of raw source values into puzzle scalars. It reports:
- 22 constructions contradict at least one known puzzle key.
- 10 remain compatible with the 83 published solved keys.
- The surviving T01–T10 group includes low/high extraction, byte/bit reversal, prefix/suffix and word-based forms, dropping or variable-length hexadecimal, and reverse-slice variants.
- The study constructs 830 preimages and 829 alternative distinct preimages for T01–T10, illustrating why individual final keys do not identify which raw source or transformation produced them.

The December 2 MAP-02 report adds a critical probability result for uniformly distributed 256-bit source inputs:
- Eight of the ten surviving transformations induce exactly the same uniform distribution for an individual output. With independent inputs, their whole-sequence distributions are also identical.
- T08 differs from uniform only with a per-input error probability of 2^-252.
- T09's variable-length hexadecimal model requires a 61-bit source value for puzzle #69; among at most 256 uniform 256-bit inputs, the required event is bounded by 2^-187.

**Interpretation:** The known final puzzle keys alone cannot distinguish several transformation models. The T09 bound is strong only under its stated uniform-source assumption and does not identify the actual source distribution or rule out a non-uniform historical generator. This is not evidence that T09 was used.

### 2. Key-position/signature statistics are not a predictive edge

The December 1–2 jackknife report uses 73 published keys and 208 signatures, grouped to account for transaction relationships. A descriptive 47/73 quarter-parity match remained above 50% when each of five groups was removed. However:
- the test was selected on the same data;
- it did not pass the original multiple-testing correction;
- there is no independent predictive validation;
- synthetic calibration indicates low power at 60% injected mean accuracy after correction.

Do not use this statistic to prioritize a half of #71's interval or to bias a search.

### 3. Historical transaction construction narrows software behavior, not key generation

The December 2 transaction report reproduces the 2015 transaction's 32.900 BTC input, 256 ordered outputs totaling 32.896 BTC, 0.004 BTC fee, and no separate change output in tested scenarios. Several historical construction paths preserve recipient order; tested Bitcoinj, Armory and mSIGNA paths shuffle by default. Bitcoin Core 0.9.3 reproduced the observed fee/no-change combination in one tested coin-selection scenario.

This is weak software-fingerprint evidence only. The historical wallet's available UTXOs and actual transaction-building program remain unknown. It does not identify the private-key generator or mask.

### 4. Open questions with possible future value

The archive identifies:
- a creator-linked original artifact (MPK, chain code, export, log, or raw-to-Puzzle script);
- reconstruction of the complete MyWallet 2012 registration flow, including all entropy sources and random-number consumption;
- product-level audits of MultiBit Classic and Hive;
- ten unresolved RNG64 constructions;
- additional signatures from a relevant key.

The first item is the highest-value evidence gate. The MyWallet/MultiBit/Hive work is historical background only until a primary source links one of those products to the puzzle. Do not begin broad seed scans from these candidates.

## Decision for our project

1. Keep the source-sequence model explicit: K[i] -> T -> P[i] -> compressed pubkey -> HASH160. Both the source generator and T remain unknown.
2. Do not spend GPU time enumerating T01–T10 separately when the published analysis shows several are distributionally equivalent under uniform inputs. First seek evidence about the raw source format, wallet export, or exact transform.
3. Do not use the reported key-position statistic to select a search subrange.
4. Do not repeat the archive's closed finite PRNG searches without a materially different model or new primary evidence.
5. Treat the archive as a research lead, not a fully reproducible independent verification package: its snapshot omits code, checkpoints and environments.

## Sources reviewed

- Archive overview: https://github.com/TanakoToshiro/bitcoin-puzzle-research
- Latest results (3 December 2026): https://github.com/TanakoToshiro/bitcoin-puzzle-research/blob/main/ru/docs/LATEST_RESULTS.md
- Research summary: https://github.com/TanakoToshiro/bitcoin-puzzle-research/blob/main/ru/docs/RESEARCH_SUMMARY.md
- MAP-01 transformation audit: https://github.com/TanakoToshiro/bitcoin-puzzle-research/blob/main/ru/reports/experiments/puzzle-key-transform-audit-20261102-v2/RESULTS.md
- MAP-02 transformation probabilities: https://github.com/TanakoToshiro/bitcoin-puzzle-research/blob/main/ru/reports/experiments/puzzle-key-transform-probability-20261202/FINAL_REPORT.md
- Key-position jackknife: https://github.com/TanakoToshiro/bitcoin-puzzle-research/blob/main/ru/reports/experiments/key-range-position-transaction-jackknife-20261202/FINAL_REPORT.md
- Historical transaction output order and fee: https://github.com/TanakoToshiro/bitcoin-puzzle-research/blob/main/en/reports/experiments/historical-transaction-output-order-20261202/FINAL_REPORT.md
- Open questions: https://github.com/TanakoToshiro/bitcoin-puzzle-research/blob/main/ru/docs/OPEN_QUESTIONS.md

No private key was recovered or tested by this review. No funds were moved or transactions broadcast.