# BitGo 100 BTC challenge — public-source refresh — 2027-01-01

## Target and scope

Address: `bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`.

This is a separate research track from Bitcoin Puzzle #71. Research here is limited to public blockchain data, public statements, public Bitcoin documentation, and reproducible local address decoding. No BitGo system, credentials, signer, signing infrastructure, or access control was accessed. No formal safe-harbor authorization has been established by the public invitation alone.

## Fresh public-source checks

- SATSORY and Puzzle #71 data were checked separately; they are not evidence about this BitGo address.
- The live tracker https://hasthebitcoinmoved.com/ was opened on 2027-01-01. It displayed “querying the Bitcoin blockchain” and dashes for balance, USD value, withdrawals, and last-checked time. Its static narrative says the wallet holds 100 BTC, but the live numerical fields did not load. This is not a current UTXO proof.
- TFTC's December 10, 2026 report states that the challenge address received the 100 BTC deposit on 2026-07-31 at 17:07 UTC in block 960,438 and reports a historical balance of 100.00022376 BTC as of that article. This is dated secondary reporting, not a January 1 balance: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
- A separate December 2026 report also describes the public invitation as having no published rules, deadline, referee, or safe-harbor terms: https://pasqualepillitteri.it/en/news/40488/bitgo-ceo-100-bitcoin-dare-anthropic
- Blockstream's documentation explains that public explorers expose address and transaction history and that address/transaction data can be queried through Esplora: https://help.blockstream.com/education/wallets/managing-and-acquiring-bitcoin/how-do-i-look-up-my-bitcoin-transaction

## Raw chain retrieval status

Direct web retrieval of the public mempool.space and Blockstream Esplora address endpoints was rejected by the available web interface in this run. The live tracker did not render its API-backed numeric values.

No raw current address-statistics JSON, UTXO JSON, complete paginated transaction history, or chain-tip height was obtained. Therefore the current balance, current UTXO set, and current no-spend status remain **unverified** in this update. Do not promote the historical 100.00022376 BTC figure to a current observation.

## What is established about the address

The prior local Bech32 decoding recorded in the December 30 evidence file identified:
- mainnet HRP `bc`
- witness version 0
- 32-byte witness program
- valid Bech32 checksum
- P2WSH scriptPubKey:
  `002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`

This update did not rerun that local decoder. The address commits to a SHA256 witnessScript hash; it does not disclose the witnessScript, signer identities, or signing threshold. Reports describing BitGo's general 2-of-3 custody architecture are not proof of the exact policy attached to this particular output absent the witnessScript or a spend.

## Issue and next evidence needed

Tracking issue #12:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/12

Next evidence required:
1. Retrieve raw address stats, UTXOs, and all paginated transactions from a working public Esplora endpoint or local Bitcoin node.
2. Record retrieval time and chain tip, then reconcile received and spent sums.
3. Keep reported BitGo custody policy distinct from facts provable from the P2WSH output.
4. Do not access custody systems, attempt key recovery, enumerate private-key space, or claim a vulnerability without reproducible independent proof.

## Test and cost status

No code or custody-system test was run in this update. No paid compute, paid API, cloud/QPU submission, or account creation was used. GitHub account billing is not visible through the available tools.
