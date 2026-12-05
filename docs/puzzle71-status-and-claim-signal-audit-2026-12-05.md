# Bitcoin Puzzle #71 status and claim-signal audit — 2026-12-05

## Scope

A dated status check of the public target and third-party pool / claim pages. This is not a key search, a claim of recovery, or a recommendation to join a scanning pool.

## Target identity and interval

- P2PKH address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`
- HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`
- Inclusive scalar interval: `[2^70, 2^71 - 1]`
- Exact width: `2^70 = 1,180,591,620,717,411,303,424`

These values match the established project target and the current puzzle catalog record.

## Public chain-status snapshot

Written in Bitcoin's puzzle #71 page reports the prize as **unclaimed** and says its own node checked the puzzle outputs at chain tip **block 978,836 on 2026-12-05**. Its page lists the three funding outputs—the original 0.071 BTC output and later 0.639 BTC and 6.39 BTC top-ups—as unspent at its latest scan. Treat this as a dated third-party node snapshot, not as a cryptographic proof of the creator's identity or of the puzzle's solution status forever.

Source: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71

The same site's full-puzzle page lists #71 among the still-unclaimed prizes at the December 5, 2026 snapshot (block 978,836).

Source: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction

## Pool dashboard snapshot

The btcpuzzle.info #71 dashboard displayed the following when checked on 2026-12-05:

- 358,195 of 33,554,432 ranges marked scanned (1.067504%)
- 179.99 billion keys/second average over 24 hours
- 33,196,237 ranges remaining
- A dashboard estimate of about 268.29 years to complete the full interval at its displayed average rate

Source: https://btcpuzzle.info/puzzles/71

These are pool-reported dashboard metrics, not independently audited coverage, and the full-range time is a rate extrapolation rather than a forecast. Random range assignment means a low aggregate coverage percentage does not imply that the target is unlikely to be in the unscanned portion.

## Unverified “key found” signal

A separate page at https://btcpuzzle.pages.dev/ displayed the phrase “Puzzle #71 — KEY FOUND!” and instructed visitors to contact a Telegram account to decrypt a PGP-encrypted report. The same page displayed 0% coverage of its own much smaller slot system and only 1 of 10,246,400 slots done. It did not publish a verifiable private key, public key, transaction ID, signed proof, or independently reproducible verification.

**Disposition: unverified claim; do not treat as a solve.** Do not send money, seed phrases, private keys, wallet files, or account credentials to the page or its Telegram contact. A genuine claim must be verifiable against the target address and confirmed on-chain, not merely announced on a webpage.

## Research conclusion

1. No verified private key or public-key preimage for #71 was found in this check.
2. No new primary evidence links the puzzle creator's deterministic wallet, root/seed, or exact masking transform to a known wallet implementation.
3. The creator's 2017 statement remains the only located creator-attributed technical description: consecutive keys from a deterministic wallet, masked to set difficulty. The exact generator, index mapping, and transform remain unresolved.
4. No scan, pool membership, paid compute, or cloud job was initiated.

## Next evidence gate

Prioritize creator-linked primary artifacts: an original wallet backup, authenticated root/MPK/xpub/chain-code material, the exact masking implementation, or a pre-existing generator artifact tied to the puzzle addresses. Do not start broad seed or scalar searches without that evidence.
