# BitGo 100 BTC challenge — public-source update (2026-12-19)

## Scope

This report is separate from Puzzle #71. It records a fresh public-source review only. No BitGo system, credential, signing infrastructure, or access control was accessed. No blockchain transaction was broadcast.

## Primary-source and reporting status

- Bitcoin Magazine published a December 10, 2026 interview page titled "BitGo CEO Mike Belshe Dares Anthropic to Steal 100 Bitcoin Bounty". The accessible page description says Belshe put 100 Bitcoin in a wallet in August and challenged Anthropic to take it. The page is available at: https://bitcoinmagazine.com/videos/bitgo-ceo-mike-belshe-dares-anthropic-to-steal-100-bitcoin-bounty
- CoinNess published a December 10, 2026 report. Its full accessible text says Belshe offered 100 BTC if Anthropic could successfully extract the Bitcoin, and explicitly says the challenge format and method for verifying success had not been disclosed: https://coinness.com/en/news/1178930
- CoinNess is secondary reporting of the interview, not the formal challenge rules.
- The latest source review did not obtain a fresh raw UTXO or transaction-history response for the published address. No December 19 balance is certified here.

## Address-format evidence retained

The 2026-12-18 local decode report records the published address as a valid mainnet Bech32 witness-v0 address with a 32-byte witness program and the corresponding P2WSH-form scriptPubKey. That decoding does not reveal the witnessScript, public keys, threshold, custody policy, current UTXOs, or balance.

See `docs/bitgo-address-decode-evidence-2026-12-18.md` for the full decode record and BIP-173/BIP-141 references.

## Confirmed vs unverified

**Confirmed from accessible public reporting:** Belshe publicly described a 100 BTC challenge; the exact format and verification method were not disclosed in the CoinNess report.

**Not independently established:** current balance, UTXO set, transaction history as of December 19, formal safe-harbor terms, witnessScript, signing threshold, and custody configuration.

## Safety boundary

Research remains limited to public blockchain data, public source statements, public Bitcoin documentation, and local deterministic tests. A public invitation is not treated as authorization to access BitGo systems or other people's infrastructure. No exploit attempt, credential access, key enumeration, or key recovery was performed.

## Sources reviewed 2026-12-19

1. Bitcoin Magazine, December 10, 2026: https://bitcoinmagazine.com/videos/bitgo-ceo-mike-belshe-dares-anthropic-to-steal-100-bitcoin-bounty
2. CoinNess, December 10, 2026: https://coinness.com/en/news/1178930
3. BIP-173: https://github.com/bitcoin/bips/blob/master/bip-0173.mediawiki
4. BIP-141: https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki

## Next evidence requirement

Obtain address-specific transaction and UTXO data from two independent public blockchain data sources, preserve retrieval timestamps and raw response hashes, and reconcile the results before stating a current balance.
