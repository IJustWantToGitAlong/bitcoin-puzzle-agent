# BitGo 100 BTC challenge — public-source refresh — 2027-01-02

## Scope

This is a separate research track from Bitcoin Puzzle #71. This update covers public statements and public blockchain lookup attempts only. No BitGo system, signer, credential, custody console, or access-control boundary was accessed.

Target address:
`bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`

## Current public lookup

- The live tracker at https://hasthebitcoinmoved.com/ was opened on 2027-01-02. It rendered “querying the Bitcoin blockchain” and dashes for balance, USD value, withdrawals, and last-checked. Its narrative says the wallet holds the full 100 BTC, but that narrative is not a current numerical UTXO result.
- The Blockstream address page opened successfully but returned only a JavaScript-required shell. Direct public Esplora API address/UTXO endpoints were inaccessible through the retrieval interface in this run.
- Therefore no raw current UTXO set, current address balance, or current no-spend status was independently established on 2027-01-02.
- The most recent detailed dated secondary-source balance found remains TFTC's 2026-12-10 report: 100.00022376 BTC, described as unmoved as of that date. It is historical, not a 2027-01-02 balance.

Sources:
- Live tracker (opened 2027-01-02; numerical fields unavailable): https://hasthebitcoinmoved.com/
- Blockstream public address page (JavaScript shell): https://blockstream.info/address/bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq
- TFTC, 2026-12-10 historical report: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
- Blockstream explainer on public block-explorer lookup: https://help.blockstream.com/education/wallets/managing-and-acquiring-bitcoin/how-do-i-look-up-my-bitcoin-transaction

## Public statements and what they establish

TFTC's 2026-12-10 article attributes the challenge to BitGo co-founder/CEO Mike Belshe, quotes his August 1, 2026 public invitation, and reports the deposit in block 960,438 on 2026-07-31 at 17:07 UTC. It describes a 2-of-3 BitGo multisignature custody setup. Those are secondary-source statements; the article's assertion about the exact wallet's signing architecture has not been independently established from a revealed witnessScript or primary BitGo wallet documentation.

BitGo's official 2026-12-21 quantum roadmap and press release state:
- More than 87% of bitcoin in BitGo custodial wallets was at addresses whose public keys remained unexposed at the time of the announcement.
- BitGo targeted 100% coverage in Q1 2027.
- BitGo reported more than 115,000 BTC migrated with BiT Global on 2026-12-12.
- BitGo targeted production readiness for lattice-based and hash-based post-quantum MPC signing by the end of Q2 2027.
- BitGo explicitly says these dates are goals, not guarantees, and quantum-risk tools do not guarantee protection against a future quantum attack.

These are company-wide roadmap statements, not evidence of the challenge address's specific script, signers, threshold, or current balance.

Official sources:
- https://www.bitgo.com/press/bitgo-publishes-post-quantum-security-roadmap-and-sets-2027-milestones
- https://www.bitgo.com/quantum-roadmap/
- https://www.bitgo.com/resources/blog/bitgo-quantum-readiness-a-dated-roadmap-starting-with-over-115-000-btc-already-migrated/

## Address/script facts carried forward

The exact challenge address was previously decoded in the repository's 2026-12-24 audit:
- HRP: `bc`
- Witness version: 0
- Witness program: 32 bytes
- Bech32 checksum polymod: `0x1`
- ScriptPubKey: `002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`

This is a P2WSH output. The address commits to the SHA-256 witnessScript hash; it does not disclose the witnessScript itself. The exact signer identities and threshold therefore remain unverified by the address alone. No witnessScript or spending witness was recovered in this refresh.

## Evidence classification

### Confirmed in this refresh
- Live tracker was reachable, but its numeric fields were unavailable.
- Blockstream's address page was reachable only as a JavaScript shell in the retrieval tool.
- BitGo's official roadmap and press release are dated 2026-12-21 and provide company-wide targets and caveats.
- TFTC's explicit numerical balance snapshot is dated 2026-12-10.

### Not established
- Current 2027-01-02 balance or UTXO set.
- Current zero-spend status from raw chain data.
- Exact witnessScript, signer identities, or signing threshold for the target output.
- Formal challenge rules or safe-harbor authorization.

## Next safe research step

Retrieve the address's raw Esplora `/address/{address}`, `/address/{address}/utxo`, and transaction-history JSON from two independent public providers, record provider timestamps and chain tips, and reconcile all outputs. Continue to avoid any access to BitGo systems, signers, credentials, or controls.

No code tests, private-key enumeration, challenge attempts, or paid services were used in this update.
