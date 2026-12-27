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
