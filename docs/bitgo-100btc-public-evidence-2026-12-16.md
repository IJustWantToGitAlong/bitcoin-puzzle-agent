# BitGo 100 BTC public challenge — evidence update (2026-12-16)

This track is independent of Puzzle #71. Scope is limited to public statements, public blockchain data, public Bitcoin specifications, and local reproducible decoding. No BitGo system or private infrastructure is in scope.

## Target and tracking
Address: `bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`
Issue #12: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/12
Research branch: `bitgo-public-analysis-2026-12-14`

## Address facts
The previously independently decoded address is mainnet Bech32 witness-v0 with a 32-byte witness program:
`45658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`
ScriptPubKey:
`002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`
Under BIP141 this is P2WSH: the program commits to SHA256(witnessScript). It does not reveal the witnessScript, public keys, threshold, key holders, or the specific BitGo custody policy.
Specification: https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki

## Fresh public-source review — 2026-12-16
1. The challenge status page https://hasthebitcoinmoved.com/ was opened today. It displayed “querying the Bitcoin blockchain” and placeholders for balance, withdrawals, and last-checked time. Although it describes itself as refreshing from mempool.space every 60 seconds, the retrieved page did not provide usable current figures. It is not evidence of a current balance in this report.
2. Mempolitics published a report dated 11 Dec 2026, based on a 10 Dec Bitcoin Magazine interview, stating Belshe said the 100 BTC remained at the address. The article reports 100.00022376 BTC at block 979,618 and zero outgoing transactions. This is a secondary report that attributes its chain data to mempool.space and Blockstream; the raw API records were not independently retrieved by this run. Source: https://mempolitics.com/story/mike-belshe-bitgo-100-bitcoin-bounty-p2wsh-no-public-key-on-chain-occ-sec-treasury-found-no-briefing-2026-12-10/
3. TFTC's 10 Dec report likewise states 100.00022376 BTC and describes the offer as an operational custody challenge. It makes an address-specific 2-of-3 claim, but that claim is not established by the address encoding alone. Source: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
4. Coin Nest's 14 Dec report says its latest ledger check was 13 Dec and showed no spend; again, this is secondary reporting, not a raw independent query by this run. Source: https://coinnestweb.com/2026/12/14/bitgos-100-btc-bounty-tests-custody-not-bitcoins-resistance-to-quantum-attacks/

## What this establishes — and does not
### Confirmed
- Address encoding is consistent with mainnet P2WSH.
- BIP141 specifies the 32-byte witness-v0 commitment semantics.
- Public reporting exists for the 100 BTC challenge and attributes a no-spend status to checks through 13 Dec.

### Secondary-source claims, not independently refreshed here
- Balance of 100.00022376 BTC at block 979,618.
- Five incoming transfers and no outgoing transaction through the reported snapshot.

### Not established
- Current 16 Dec UTXO set, balance, or spend status from raw explorer/node data.
- Exact witnessScript or public keys.
- Whether this particular output is 2-of-3 or uses BitGo's generic documented wallet architecture.
- Formal challenge rules, verification procedure, deadline, referee, or safe-harbor authorization.

An unmoved output does not prove that a particular AI system attempted and failed. A P2WSH address does not itself reveal a public key or the hidden script. The challenge, as publicly framed, concerns custody/operational security; it is not a reproducible cryptographic break of ECDSA.

## Retrieval limitations
Direct API requests to:
- https://mempool.space/api/address/bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq
- https://blockstream.info/api/address/bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq
were inaccessible through the current research interface. The status page also returned placeholders. A local Bitcoin node or a future successful raw API retrieval from two independent explorers is still needed for current UTXO reconciliation.

## Safety and cost
No BitGo systems, credentials, accounts, signing infrastructure, or access controls were accessed. No phishing, social engineering, intrusion, malware, exploit attempt, key recovery, or 256-bit private-key enumeration. No emails, applications, or challenge-organizer contact. No paid API, cloud compute, QPU job, AWS/Braket, subscription, or credits. Cost: $0.
