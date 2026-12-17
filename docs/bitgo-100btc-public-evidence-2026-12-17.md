# BitGo 100 BTC public challenge — evidence update (2026-12-17)

This research track remains separate from Puzzle #71. Scope is limited to public statements, public Bitcoin documentation, public blockchain records, and local reproducible decoding. No BitGo systems or private infrastructure are in scope.

## Target
`bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`

## Fresh source review
1. Bitcoin Magazine published its interview with Mike Belshe on 10 Dec 2026: https://bitcoinmagazine.com/videos/bitgo-ceo-mike-belshe-dares-anthropic-to-steal-100-bitcoin-bounty . The video page is indexed and dated 10 Dec, but its media/transcript was not independently retrievable through this research interface.
2. Mempolitics opened and read on 17 Dec (article dated 11 Dec): https://mempolitics.com/story/mike-belshe-bitgo-100-bitcoin-bounty-p2wsh-no-public-key-on-chain-occ-sec-treasury-found-no-briefing-2026-12-10/ . It attributes to Belshe's 10 Dec interview the statement that the 100 BTC remained at the address. It reports 100.00022376 BTC at block 979,618 and no outgoing transactions in that snapshot. It explains that P2WSH reveals a script hash, not the witnessScript or its public keys before spending. These are secondary-source claims; raw API records were not retrieved in this run.
3. The status page https://hasthebitcoinmoved.com/ was opened on 17 Dec. It still displayed “querying the Bitcoin blockchain” and placeholders for balance, withdrawals, and last-checked time. Its retrieved content therefore does not establish a live balance or current spend status.
4. CoinNess's 10 Dec report says the challenge format and verification method were not disclosed: https://coinness.com/en/news/1178930 . This reinforces that there is no independently established formal challenge rule set in the reviewed material.

## Confirmed technical interpretation
The address was independently decoded in the earlier report as mainnet Bech32 witness version 0 with a 32-byte witness program:
`45658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`
ScriptPubKey:
`002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1b03225be3019`

BIP141 defines this as P2WSH, a SHA-256 commitment to a witnessScript: https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki . The address itself does not disclose the script, public keys, threshold, signers, or address-specific BitGo custody policy.

## Evidence classification
### Confirmed from protocol/address decoding
- Mainnet witness-v0 32-byte P2WSH format and commitment semantics.
- The status page retrieved today did not supply usable balance or withdrawal fields.
- CoinNess reports that challenge format and verification details were undisclosed.

### Secondary-source reports
- Belshe said in the 10 Dec interview that the funds remained at the address.
- 100.00022376 BTC at block 979,618 and no outgoing transaction in the Mempolitics-reported snapshot.
- No raw independent UTXO reconciliation was performed today.

### Not established
- Current 17 Dec UTXO set, balance, or spend status from raw explorer/node data.
- Exact witnessScript, public keys, signing threshold, or key holders.
- Formal rules, referee, deadline, verification procedure, or safe-harbor authorization.
- Any vulnerability or attempted access.

An unchanged balance is not proof of a cryptographic break or its absence. A P2WSH address does not expose a public key or spending script by itself.

## Retrieval limitations
The status page returned placeholders. Direct raw mempool.space and Blockstream address API records were not retrieved during this run. The Bitcoin Magazine video page was indexed but inaccessible for transcript extraction. A local Bitcoin node or successful raw retrieval from two independent public explorers is still required for current UTXO reconciliation.

## Safety and cost
No BitGo systems, credentials, accounts, signing infrastructure, or access controls were accessed. No intrusion, phishing, malware, exploit attempt, key recovery, or private-key enumeration. No emails, applications, or challenge-organizer contact. No AWS, paid API, cloud compute, QPU job, subscription, rented GPU, or credits. No candidate search was run by this research update. Cost: $0 intentionally incurred.
