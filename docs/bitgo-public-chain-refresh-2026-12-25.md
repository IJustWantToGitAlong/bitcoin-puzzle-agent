# BitGo 100 BTC public challenge — source refresh 2026-12-25

## Address and scope
Challenge address: bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq

Research remains limited to public-chain data, public source statements, public Bitcoin documentation, and local reproducible tests. No BitGo systems, credentials, signers, or access controls are to be accessed. No formal rules or safe-harbor authorization have been established by the reviewed material.

## Current public-source observations
- A fresh search on 2026-12-25 found TFTC reporting a balance of 100.00022376 BTC as of 2026-12-10. This is a dated secondary-source snapshot, not a 2026-12-25 balance.
  Source: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
- Pasquale Pillitteri reports 100.00022376 BTC at block 979,183 on 2026-12-07 and no outgoing transaction at that snapshot.
  Source: https://pasqualepillitteri.it/en/news/40488/bitgo-ceo-100-bitcoin-dare-anthropic
- The public status page was crawled on 2026-12-25 but its balance/withdrawal/last-checked fields displayed dashes, so it supplied no usable live value.
  Source: https://hasthebitcoinmoved.com/
- Direct attempts to open the public Esplora address, /utxo, and /txs API endpoints through the web retrieval interface failed as inaccessible. No raw UTXO or transaction JSON was obtained in this run.
- Therefore current balance, current UTXO set, and no-spend status as of 2026-12-25 remain unverified by this run.

## Official BitGo roadmap context (not proof about this challenge output)
BitGo published its quantum-readiness roadmap on 2026-12-21. It states:
- More than 87% of bitcoin in BitGo custodial wallets is at addresses whose public keys remain unexposed, with a Q1 2027 target of 100%.
- Automated bitcoin exposure remediation is planned for Q1 2027.
- Production readiness for lattice-based and hash-based post-quantum MPC signing is targeted by end Q2 2027.
- BitGo describes Bitcoin Bunker Mode as research into additional protection under Bitcoin's existing protocol.

Official sources:
- https://www.bitgo.com/resources/blog/bitgo-quantum-readiness-a-dated-roadmap-starting-with-over-115-000-btc-already-migrated/
- https://www.bitgo.com/press/bitgo-publishes-post-quantum-security-roadmap-and-sets-2027-milestones/

These are BitGo's statements and targets. They do not disclose the witnessScript, signer identities, threshold, or policy of the specific 100 BTC output.

## Technical status
- The address decodes as mainnet Bech32 witness v0 with a 32-byte witness program (P2WSH); prior repository work records scriptPubKey 002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019.
- The witnessScript is not revealed by the address alone. It would ordinarily be revealed in a spending witness; no raw spend data was obtained in this run.
- Public reporting describes 2-of-3 BitGo multisig custody, but that exact signing policy for this particular output is not independently established here.
- Public challenge post has no clearly published formal rules, deadline, or safe-harbor scope in the sources reviewed.

## Limits and next steps
1. Obtain address stats, UTXOs, and complete transaction history from a public Esplora-compatible source and preserve raw JSON with retrieval timestamp and tip height.
2. Independently verify the 100 BTC funding transaction and any later outputs/spends.
3. Keep claims about custody architecture distinct from facts provable from the P2WSH address.
4. Do not attempt private-key recovery, 256-bit enumeration, BitGo system access, or access-control bypass.
