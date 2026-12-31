# BitGo 100 BTC challenge — public-source refresh — 2026-12-31

## Target and scope

Address: `bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`.

This remains separate from Puzzle #71. Research is limited to public blockchain data, public sources, public Bitcoin documentation, and local reproducible decoding. No BitGo systems, credentials, signers, signing infrastructure, or access controls were accessed. No formal safe-harbor scope has been established by the public invitation alone.

## Fresh public-source checks

- The live tracker was searched on 2026-12-31. Its rendered page still shows dashes for the balance, USD value, withdrawals, and last-checked fields, despite its narrative text describing the wallet as holding the full 100 BTC: https://hasthebitcoinmoved.com/
- A recent TFTC report describes the original 100 BTC deposit as landing on 2026-07-31 at 17:07 UTC in block 960,438 and says the coins had not moved at the time of its report. This is dated secondary reporting, not a current raw UTXO proof: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
- The historical detailed figure 100.00022376 BTC appeared in December 7/10 reporting, but was not confirmed as a current balance in this run.
- BitGo's official December 21, 2026 roadmap says over 87% of bitcoin in BitGo custodial wallets is held at addresses with unexposed public keys; BitGo targets 100% coverage in Q1 2027 and production readiness for two post-quantum signing implementations by Q2 2027. These are company statements and targets, not an audit of this challenge wallet:
  https://www.bitgo.com/technical-insights/bitgo-quantum-readiness-roadmap/
  https://www.bitgo.com/press/bitgo-publishes-post-quantum-security-roadmap-and-sets-2027-milestones

## Raw explorer/API retrieval attempt

Direct web retrieval of the public Blockstream and mempool Esplora address API endpoints was rejected by the available web interface in this run. No raw current address-statistics JSON, UTXO JSON, or paginated transaction list was obtained.

Therefore current balance, current UTXO set, and current no-spend status remain unverified in this run. Do not restate 100.00022376 BTC as a December 31 observation.

## Address and script facts

The previous local BIP173 decoder audit (documented in the December 30 report) decoded the supplied address as:
- HRP `bc` (Bitcoin mainnet)
- witness version 0
- valid Bech32 polymod `0x1`
- 32-byte witness program
- scriptPubKey `002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`
- P2WSH output template

That local decode was not rerun in this update. A P2WSH address commits to a SHA256 witnessScript hash; it does not disclose the witnessScript, signer identities, or signing threshold. The reported 2-of-3 custody description remains unverified for this exact output absent a public witnessScript or spend.

## Issue and next evidence needed

Issue #12 remains the tracking record:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/12

Next evidence needed:
1. Obtain raw current address statistics, UTXO JSON, and complete paginated transaction data from a working public Esplora endpoint or local Bitcoin node.
2. Record chain tip and retrieval time and reconcile funded/spent sums.
3. Keep reported custody policy distinct from what the P2WSH address proves.
4. Do not access custody systems, attempt key recovery, enumerate private-key space, or claim a vulnerability without reproducible independent proof.

## Costs and test status

No code test suite or custody-system test was run in this update. No paid compute, paid API, cloud/QPU submission, or account creation was used. GitHub account billing is not visible through the available tools.
