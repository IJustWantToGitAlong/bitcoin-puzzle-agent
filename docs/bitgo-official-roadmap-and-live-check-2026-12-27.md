# BitGo 100 BTC challenge — official roadmap and live-source check — 2026-12-27

## Target and authorization boundary
Challenge address: `bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`.

This remains a separate research track from Puzzle #71. Work is limited to public-chain records, public statements, public Bitcoin documentation, and local reproducible tests. No BitGo systems, credentials, signers, signing infrastructure, or access controls were accessed. The public invitation is not formal scope authorization; formal challenge rules and safe-harbor terms remain unestablished.

## New official primary source — 2026-12-21
BitGo's official press release confirms publication of its post-quantum security roadmap:
https://www.bitgo.com/press/bitgo-publishes-post-quantum-security-roadmap-and-sets-2027-milestones
Published 2026-12-21; accessed 2026-12-27.

BitGo states:
- More than 87% of bitcoin in BitGo custodial wallets is at addresses whose public keys remain unexposed onchain.
- BitGo targets 100% coverage in Q1 2027 and plans automated Bitcoin exposure migration in Q1 2027.
- BitGo reports more than 115,000 BTC of WBTC reserves migrated with BiT Global on 2026-12-12 to newly generated addresses whose public keys had not been revealed onchain.
- BitGo says it has implemented multiparty signing for lattice-based and hash-based post-quantum signature schemes and targets production readiness across HSMs and SDK by Q2 2027.
- BitGo describes Bitcoin Bunker Mode as research into additional protection under Bitcoin's existing protocol.

The press release expressly notes that quantum-risk tools do not guarantee protection against any future quantum attack and that the roadmap dates are goals, not guarantees. These are company statements and forward-looking targets, not independently audited results.

## Challenge-address public explorer check
- A direct Blockstream Explorer address page was opened on 2026-12-27, but it returned only a JavaScript-required shell, not address statistics:
  https://blockstream.info/address/bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq
- A direct attempt to open the Blockstream Esplora address API through the web retrieval interface was inaccessible:
  https://blockstream.info/api/address/bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq
- Mempool.space's direct address/API endpoints were also inaccessible through the web retrieval interface in this run.
- The public tracking page still displayed dashes for balance, withdrawals, and last-checked fields:
  https://hasthebitcoinmoved.com/
- TFTC's 2026-12-10 article reports 100.00022376 BTC and no movement as of its dated snapshot:
  https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
- Pasquale Pillitteri's 2026-12-07 article reports the same balance at block 979,183:
  https://pasqualepillitteri.it/en/news/40488/bitgo-ceo-100-bitcoin-dare-anthropic

No current raw UTXO JSON, current chain-tip-linked address stats, or complete current transaction list was retrieved on 2026-12-27. Therefore the current balance and current no-spend status remain unverified; do not restate the December 7/10 figure as today's balance.

## Address/script facts and limits
The repository's independent decoder previously identified mainnet Bech32 witness version 0, a 32-byte witness program, and P2WSH scriptPubKey:
`002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`.

P2WSH commits to a SHA256 witnessScript hash. The address alone does not reveal the witnessScript, signer identities, or signing threshold. Public secondary reporting describes 2-of-3 custody, but this specific output's policy has not been independently proven from its witnessScript or a spending transaction.

## Next evidence needed
1. Retrieve raw Esplora `/address/:address`, `/utxo`, and paginated `/txs` responses from an accessible public endpoint or a locally operated node; record retrieval time and chain tip.
2. Reconcile funded and spent output sums independently.
3. Obtain the actual witnessScript only if it is publicly revealed in an on-chain spend; do not infer it from the address.
4. Continue to avoid all key recovery, private-key enumeration, custody-system access, or signing-infrastructure access.

## Test status
This update is research/documentation only. No code tests or cryptographic exploit tests were run.


## Fresh public-source refresh — 2026-12-28 08:11 Pacific

### Current challenge-address status
A fresh search on 2026-12-28 found no current raw UTXO response or current chain-tip-linked transaction list for the challenge address. The live tracking page still renders dashes for balance, USD value, withdrawals, and last-checked fields:
https://hasthebitcoinmoved.com/

The most recent dated detailed public transaction reconciliation located in this run remains the 2026-12-07 report. It lists five confirmed incoming outputs: 100 BTC in block 960,438 on July 31; then 2,900 sats (Aug 3), 10,998 sats (Aug 4), 600 sats (Aug 7), and 7,878 sats (Aug 8). These total 100.00022376 BTC. That report says zero spends as of its dated check, but it does not establish December 28 status.
Source: https://pasqualepillitteri.it/en/news/40488/bitgo-ceo-100-bitcoin-dare-anthropic

A December 10 TFTC report also stated 100.00022376 BTC and no movement as of its own dated snapshot:
https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge

A December 11 Mempolitics article attributes to Mike Belshe's Dec 10 interview the statement that the 100 BTC remained there and reports an address observation at block 979,618. This is secondary reporting and not a fresh chain query:
https://mempolitics.com/story/mike-belshe-bitgo-100-bitcoin-bounty-p2wsh-no-public-key-on-chain-occ-sec-treasury-found-no-briefing-2026-12-10/

Conclusion: current balance and no-spend status remain unverified as of this run. Do not repeat 100.00022376 BTC as a current Dec 28 fact.

### New official BitGo source
BitGo's official press release dated 2026-12-21 says over 87% of bitcoin in BitGo custodial wallets is at addresses whose public keys remain unexposed onchain; BitGo targets 100% in Q1 2027 and post-quantum MPC production readiness by Q2 2027. It also reports a Dec 12 migration of more than 115,000 BTC with BiT Global. These are company statements and forward-looking targets, not independently audited facts about the challenge output.
Official source: https://www.bitgo.com/press/bitgo-publishes-post-quantum-security-roadmap-and-sets-2027-milestones

### Technical boundary
The target remains a P2WSH address (v0, 32-byte witness program). The address commits to a SHA256 witnessScript hash; it does not reveal the script, signer identities, or threshold. No public spend has been verified in this run to reveal the witnessScript. Public invitation still does not establish formal safe-harbor authorization to access BitGo systems. Research remains restricted to public blockchain data, public sources, and local reproducible checks.

### Tests and limits
Research/documentation only. No code or cryptographic tests were run. No current raw UTXO JSON was retrieved, no signing infrastructure was accessed, and no key recovery or private-key enumeration was attempted.


## Fresh official-source refresh — 2026-12-29

BitGo's official roadmap article was opened again on 2026-12-29. The article is dated 2026-12-21 and reiterates that BitGo reports over 87% of bitcoin in its custodial wallets at addresses whose public keys remain unexposed, targets 100% in Q1 2027, and targets production readiness for lattice-based and hash-based post-quantum MPC signing across HSMs and SDK by end of Q2 2027. BitGo describes the December 12 migration of more than 115,000 BTC with BiT Global. These are BitGo company statements and forward-looking targets; they do not establish custody, signer policy, or the status of this particular challenge output.
Primary source (opened 2026-12-29; article dated 2026-12-21): https://bitgo.com/resources/blog/bitgo-quantum-readiness-a-dated-roadmap-starting-with-over-115-000-btc-already-migrated/

A fresh web search on 2026-12-29 again found the live challenge tracker displaying dashes for balance, withdrawals, and last-checked fields. The most recent detailed dated numerical reports surfaced remain the December 7 and December 10 reports of 100.00022376 BTC. No current raw UTXO JSON, chain-tip-linked Esplora response, or current transaction list was retrieved in this run. Therefore the current balance and no-spend status remain unverified; the historical amount must not be restated as a current December 29 balance.
Tracker: https://hasthebitcoinmoved.com/
December 7 report: https://pasqualepillitteri.it/en/news/40488/bitgo-ceo-100-bitcoin-dare-anthropic
December 10 report: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge

No BitGo system, credentials, signer, or signing infrastructure was accessed. No key recovery, private-key enumeration, or exploit testing was performed. This refresh was documentation only; no code tests were run.
