# BitGo 100 BTC challenge — public-source refresh — 2026-12-30

## Target and scope

Address: `bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`.

This track remains separate from Bitcoin Puzzle #71. Work here is restricted to public blockchain data, public sources, and local reproducible decoding. No BitGo systems, credentials, signers, signing infrastructure, or access controls were accessed. The public invitation does not establish formal rules or safe-harbor authorization.

## Fresh public-source check

- The live "Has the Bitcoin moved?" tracker was searched on 2026-12-30. Its rendered page still showed dashes for balance, withdrawals, and last-checked time; it did not provide a usable current balance observation.
  https://hasthebitcoinmoved.com/
- TFTC's recent report says Mike Belshe deposited 100 BTC on 2026-07-31 and reports that the coins had not moved at the time of its own report. It does not provide raw UTXO JSON in the retrieved page excerpt, so it is secondary dated reporting, not a current independent chain proof.
  https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
- The detailed numerical historical report remains 100.00022376 BTC, including small later deposits, as reported in the December 7/10 reporting. Do not restate this as the December 30 balance.
  https://pasqualepillitteri.it/en/news/40488/bitgo-ceo-100-bitcoin-dare-anthropic
- BitGo's official December 21, 2026 roadmap says over 87% of bitcoin in BitGo custodial wallets is at addresses whose public keys remain unexposed, targets 100% in Q1 2027, and targets post-quantum MPC production readiness by Q2 2027. It expressly describes dates as goals, not guarantees. These are BitGo company statements and do not establish this challenge output's custody configuration.
  https://www.bitgo.com/press/bitgo-publishes-post-quantum-security-roadmap-and-sets-2027-milestones

Conclusion: current address balance, current UTXO set, and current no-spend status remain unverified in this run. No raw current Esplora/mempool response or full transaction list was retrieved.

## Independent local address decoding

A local implementation of the BIP173 Bech32 checksum and 5-to-8 bit conversion was run against the exact supplied address. Observed results:
- HRP: `bc` (Bitcoin mainnet)
- Witness version: `0`
- Bech32 polymod: `0x1` (valid checksum)
- Witness program length: 32 bytes
- Witness program: `45658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`
- Resulting scriptPubKey: `002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`
- Classification: P2WSH (witness v0 with 32-byte program).

This verifies the address encoding and output-script template, not the committed witnessScript contents. The 32-byte program is the SHA256 commitment to a witnessScript; it does not reveal that script, signer identities, or signing threshold. The reported 2-of-3 custody description remains unverified for this exact output absent a publicly revealed witnessScript or spend.

## Next evidence needed

1. Obtain raw current address statistics, UTXO JSON, and paginated transaction data from a working public Esplora endpoint or local Bitcoin node.
2. Record chain tip and retrieval time, then independently reconcile funded and spent sums.
3. Do not infer the witnessScript or signer policy from the P2WSH address alone.
4. Continue excluding custody-system access, key recovery, private-key enumeration, and exploit attempts.

## Test and cost status

The local address decoder was executed for this exact public address; its output is recorded above. No code test suite, cryptographic exploit test, or custody-system test was run. No paid compute, paid API, cloud/QPU submission, or account creation was used. GitHub account billing is not visible through the available tools.
