# BitGo 100 BTC public challenge — evidence update (2026-12-15)

This report is strictly separate from Puzzle #71. It covers public sources and public-chain interpretation only. It does not establish authorization to access BitGo or any other system.

## Target
Address: `bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`
Tracking issue: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/12

## Address facts retained from the independently recorded decode
- Network HRP: bc (mainnet)
- Witness version: 0
- Witness program: 32 bytes
- Witness program: `45658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`
- ScriptPubKey: `002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`
- BIP141 interpretation: version-0 32-byte witness program is P2WSH, a SHA256 commitment to a witnessScript. The address alone does not reveal the script, public keys, threshold, key holders, or custody configuration.
- Specification: https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki

## Fresh public-source review — 2026-12-15
### What current reporting says
1. CoinNess, dated December 10, 2026, reports that Mike Belshe publicly challenged Anthropic with a 100 BTC offer, based on a Bitcoin Magazine video. It explicitly says the specific challenge format and success-verification method were not disclosed.
   Source: https://coinness.com/en/news/1178930
2. TFTC, dated December 10, reports 100.00022376 BTC and says the address had not moved as of December 10. Its narrative describes the challenge as a test of BitGo operational custody, and it asserts a 2-of-3 model. Treat the address-specific 2-of-3 assertion as secondary-source characterization, not proof from the address.
   Source: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
3. Coin Nest, dated December 14, reports that its latest ledger check was December 13 at 14:41 Beijing time and showed no spending. It correctly distinguishes a P2WSH script commitment from a revealed public key and cautions that the particular output's 2-of-3 policy is not established by the address. This is one secondary report, not an independently queried raw API response.
   Source: https://coinnestweb.com/2026/12/14/bitgos-100-btc-bounty-tests-custody-not-bitcoins-resistance-to-quantum-attacks/

### What could not be independently refreshed
Direct mempool.space and Blockstream API address/UTXO endpoints were inaccessible through the current research interface. Search-result snippets and third-party article statements are not substitutes for raw chain data. Therefore this report does NOT assert a verified December 15 balance, UTXO set, tx count, or spend status.
Public read-only explorer links:
- https://mempool.space/address/bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq
- https://blockstream.info/address/bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq

## Interpretation
- Confirmed by address encoding and BIP141: this is a v0 P2WSH output with a 32-byte script hash.
- Not established by the address: that the actual witness script is multisig, that it is 2-of-3, or that BitGo's generic wallet architecture is the exact policy used for this output.
- The December 10 and 14 articles provide attributed public descriptions, but the formal challenge rules, verification process, deadline, and safe-harbor scope remain undisclosed in the primary material retrieved.
- An unspent address does not prove that any particular AI system attempted and failed.
- This challenge is an operational custody challenge as publicly framed; it is not a direct test of breaking ECDSA or of quantum key recovery from a disclosed public key.

## Evidence classification
### Confirmed
- Supplied address decodes as mainnet Bech32 witness-v0 with 32-byte witness program.
- BIP141 classifies that form as P2WSH.
- CoinNess explicitly reports that challenge format and verification method were not disclosed (Dec 10).
### Secondary-source claims
- TFTC reports 100.00022376 BTC as of Dec 10 and characterizes the custody arrangement as 2-of-3.
- Coin Nest reports no spend as of its Dec 13 ledger check.
### Unverified
- Exact witnessScript, public keys, signing threshold, key holders, and address-specific BitGo custody configuration.
- Raw current UTXO set and balance as of Dec 15.
- Formal challenge rules, referee, safe-harbor authorization, and deadline.

## Next safe milestone
Obtain the address transaction and UTXO JSON from two independent public explorers or a local Bitcoin node, record the retrieval time and best-chain block height, and reconcile all outpoints. If the P2WSH output remains unspent, its witnessScript remains undisclosed by the address alone. Do not infer it from generic BitGo product documentation.

## Safety and cost
No BitGo systems, credentials, accounts, signing infrastructure, or access controls were accessed. No social engineering, intrusion, exploit attempt, key recovery, or 256-bit private-key enumeration. No email or application sent. No paid API, cloud compute, QPU job, AWS/Braket, subscription, or credits. Cost: $0.
