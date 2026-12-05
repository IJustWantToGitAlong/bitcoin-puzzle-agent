# Creator's "leading 000...0001" mask: what it does and does not establish

Date: 5 December 2026

## Executive result

The 27 April 2017 post attributed to the account that says "I am the creator" describes the construction as "consecutive keys from a deterministic wallet (masked with leading 000...0001 to set difficulty)." This is meaningful evidence that the published puzzle scalars were constrained by a difficulty prefix. It does **not** specify a byte-level or integer-level transformation from source wallet key K[i] to puzzle scalar P[N].

For Puzzle N, the publicly known range is:

\[
2^{N-1} \le P_N < 2^N.
\]

For #71 this is exactly [2^70, 2^71 - 1]. The prefix condition is therefore a range constraint, not yet a recovered generator or a complete mask algorithm.

## Primary statement and chain cross-check

- Bitcointalk post #248, message 18765941, dated 27 April 2017: https://bitcointalk.org/index.php?topic=1306983.msg18765941#msg18765941
- Archived thread copy (25 November 2017): https://web.archive.org/web/20171125195524/https://bitcointalk.org/index.php?topic=1306983.0;all
- Reproducible archive/transaction cross-check and captured SHA-256: https://gist.github.com/apeirs/1cdf2c734ef17ad4c6a3e8cc1c30cbad

The same post also describes the keys as a "crude measuring instrument" and says the puzzle range is intended to measure community cracking strength. Its 2017 redistribution statement matches the observed 2017 transaction amounts and range selection; that corroborates the post's operational relevance, not the poster's civil identity or the precise key-generation code.

## Exact known constraint

For puzzle number N, the puzzle scalar P_N must satisfy:

- all bits above bit N-1 are zero;
- bit N-1 is one;
- bits N-2 through 0 are not specified by the prefix statement.

Thus the prefix reveals no additional relation among the lower bits, no source index, and no seed.

## One plausible transform — explicitly unverified

A natural implementation consistent with the phrase is:

\[
P_N = 2^{N-1} + (K_i \bmod 2^{N-1}),
\]

equivalently, for a nonnegative integer K_i:

\[
P_N = (K_i \mathbin{\&} (2^N-1)) \mathbin{|} 2^{N-1}.
\]

This takes the low N-1 bits of a source value and forces the leading one. It is only a candidate interpretation. The post does not say "modulo", "AND", "OR", "truncate", identify the source byte order, or explain invalid-scalar handling. Other constructions can satisfy the same prefix and interval.

## What remains unknown

1. Exact transform T from deterministic-wallet source key K[i] to puzzle scalar P_N.
2. Whether the source key is a 256-bit scalar, a seed-derived integer, or another intermediate.
3. Which source index maps to puzzle number N (zero-based, one-based, skipped indices, or another mapping).
4. Whether source indices are sequential in one chain or span receive/change/account branches.
5. Endianness and byte serialization before masking.
6. Whether the operation is truncation, modular reduction, a bitwise mask, or a different mapping.
7. How zero, values at/above secp256k1 order n, or any invalid intermediate are handled.
8. The deterministic-wallet family, seed/root, and any creator-linked artifact.

The 83 solved keys obey the public puzzle ranges, but that is expected by construction and does not identify the source wallet or seed. A solved scalar P_N can validate a proposed source-to-puzzle mapping only when the source key material or a creator-linked root/artifact is independently available.

## Consequence for the research plan

- Keep the exact Puzzle #71 interval and address-only HASH160 verification unchanged.
- Do not describe T as recovered. The prefix/range condition is known; the byte-level mapping is not.
- Do not turn the creator's explanatory phrase, username, transaction dates, or generic historical tool examples into seed guesses.
- Reopen narrow derivation work only if primary evidence supplies a wallet backup, MPK/xpub/chain code, dated mask source, authenticated technical creator message, or a pre-existing artifact linking a generator and seed material to puzzle addresses.
- If such evidence appears, first implement a tiny known-answer transform test against solved puzzle scalars, including index base, byte order, and boundary handling. Only then assess whether it meaningfully narrows #71.

## Decision

**The creator's wording narrows the output condition, but does not close the mask-transform gap.** The only justified statement today is that P_N has the N-bit difficulty prefix/range. The proposed low-bit truncation plus forced leading bit is a falsifiable candidate, not a fact.

No Puzzle #71 private key was recovered. No candidate scalar search, seed guessing, or transaction construction was performed.
