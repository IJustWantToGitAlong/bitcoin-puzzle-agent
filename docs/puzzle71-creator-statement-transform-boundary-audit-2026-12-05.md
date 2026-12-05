# Puzzle #71 creator-statement and transform-boundary audit — 2026-12-05

## Executive result

The best public description of the construction remains the 27 April 2017 BitcoinTalk statement by the account `saatoshi_rising`: “consecutive keys from a deterministic wallet (masked with leading 000...0001 to set difficulty).” The same post says “I am the creator.” This is a primary record of what that account claimed, not cryptographic proof that the account controlled the 2015 funding outputs.

Primary forum record:
- https://bitcointalk.org/index.php?topic=1306983.1160
- Claimed-post permalink cited by independent catalog: https://bitcointalk.org/index.php?topic=1306983.msg18765941#msg18765941

## What the wording supports

For puzzle number n, the published interval is:

- lower bound: 2^(n-1)
- upper bound (exclusive): 2^n
- puzzle #71: [2^70, 2^71)

The phrase “leading 000...0001” is consistent with setting bit n-1 and clearing all bits above it. A commonly discussed construction is:

`P(n) = 2^(n-1) | (K(n) & (2^(n-1)-1))`

where K(n) is a source-wallet scalar. This expression is a plausible implementation of the stated leading-bit mask, but the post does not publish code, byte order, scalar conversion, or the exact low-bit operation. Do not call this exact operator proven.

The phrase “consecutive keys” most naturally indicates consecutive deterministic-wallet derivation outputs/indices, not consecutive integer scalars. That interpretation is historically plausible but still does not identify the wallet family, seed, index origin, branch, or derivation formula.

## Independent solved-key audit: what it does and does not prove

A third-party public audit reports that 82 solved puzzle keys all satisfy the expected interval invariant: bit n-1 set, all bits at positions >= n clear. That is consistent with the published puzzle ranges and the creator statement. It does not distinguish AND-mask from any other transform that maps a scalar into the same interval, and it does not identify K(n).

Reference:
- https://github.com/lutfiEmre/bitcoin-puzzle-71-research/blob/main/SOLVED_KEY_TRANSFORM_AUDIT.md

## Authorship and chain evidence

The 2017 post contains a first-person authorship claim and a promise to redistribute funds from puzzles 161–256. Later on-chain movement matching the promised redistribution is corroborative context, but it is not a cryptographic signature binding the forum account to the 2015 funding transaction. The account's authorship should remain “claimed / circumstantially supported,” not “proven.”

A useful source synthesis:
- https://lotterypuzzle.org/theories/
- https://puzzles.agntn.dev/authors/saatoshi-rising

## Current public status snapshot

At retrieval on 2026-12-05:
- Written in Bitcoin reports #71 unclaimed and its three funding outputs unspent at its own node snapshot dated 2026-12-02, block 978,435.
- BTC Puzzle pool page reports 1.067504% of its 33,554,432 ranges scanned, with a displayed average speed of 179.99 billion keys/s over 24 hours and a rough 268-year full-space estimate at that rate. These are third-party pool dashboard figures, not an independent proof that every reported range was validly and uniquely covered, and the estimate is not a prediction.

References:
- https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71
- https://btcpuzzle.info/puzzles/71

## Research decisions

1. Keep the following as separate unknowns: wallet family, seed/root, index mapping, branch, scalar serialization, mask transform, and compressed public-key/address serialization.
2. Do not infer a unique transform from the interval invariant alone.
3. Do not infer creator identity from an unsigned forum post or a matching transaction pattern alone.
4. Reopen a compute hypothesis only when primary creator-linked material or a reproducible historical artifact identifies enough of the source sequence and transformation to narrow the candidate family.
5. No seed scan, private-key scan, candidate generation against #71, paid compute, cloud job, or QPU job was run for this audit. No key was found.

## Bottom line

The creator's public wording makes a deterministic sequence plus a range-setting mask the strongest stated model. It does not supply the seed or a unique transform, and it does not establish that any particular legacy wallet (Armory, Electrum, Casascius BAU, or another tool) was used. The next useful discovery is creator-linked provenance, not a wider blind scan.
