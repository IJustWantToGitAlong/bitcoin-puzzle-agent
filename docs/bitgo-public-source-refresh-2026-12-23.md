# BitGo 100 BTC challenge — public-source refresh — 2026-12-23

## Scope

This note concerns only the public address:
`bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`

It is separate from Puzzle #71. Research is limited to public reporting and protocol documentation. No BitGo systems, credentials, signing infrastructure, or access controls were accessed. No transaction was constructed or signed.

## Freshly opened reporting

### TFTC — December 10, 2026

TFTC's article, opened on 2026-12-23, says that as of December 10 the address held 100.00022376 BTC and that the funds had not moved. It identifies the funding event as July 31, 2026 at 17:07 UTC, block 960,438, and links the address to mempool.space.

Source: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
Page lines observed: 15-21 (publication date), 33-40 (dated balance and funding), 66-75 (what would establish a spend and cited sources).

TFTC describes a 2-of-3 custody arrangement in its narrative (lines 50-54), but that description is not an independently decoded witnessScript or output-specific proof. Treat it as the publisher's description, not a verified property of this exact UTXO.

### Pasquale Pillitteri — December 7, 2026 snapshot

The article, opened on 2026-12-23, reports 100.00022376 BTC at block 979,183, five incoming transactions and no withdrawals as of December 7. It says the balance agreed between mempool.space and Blockstream (lines 76-86 and 96-108).

Source: https://pasqualepillitteri.it/en/news/40488/bitgo-ceo-100-bitcoin-dare-anthropic

It also states that the public post did not specify rules, deadline or referee (lines 87-95). This is a secondary-source report about the public challenge, not formal safe-harbor authorization.

## Confirmed protocol facts

The independent Bech32 decode recorded in:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/bitgo-public-analysis-2026-12-14/docs/bitgo-independent-bech32-verification-2026-12-20.md

establishes the supplied string as mainnet witness version 0 with a 32-byte witness program and scriptPubKey:

`002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`

BIP-141 defines witness-v0 32-byte programs as P2WSH and specifies that the witness supplies a script whose SHA256 must match the program:
https://bitcoin.org/bip/141/

Bitcoin Core's SegWit wallet guide independently documents the native P2WSH scriptPubKey form and SHA256 witnessScript commitment:
https://bitcoincore.org/en/segwit_wallet_dev/

The address alone does not reveal the witnessScript, public keys, signer identities, threshold, wallet product, or address-specific custody policy.

## Current-state limitations

The latest numerical balance supported by the opened sources is the December 7 snapshot at block 979,183; TFTC also reports the same amount as of December 10. These are dated secondary reports. This check did not retrieve raw current UTXO data from an independently queried node or explorer API. Therefore no December 23 balance or current unspent status is asserted.

The public tracker previously inspected rendered placeholders rather than usable live figures. A fresh raw blockchain response remains necessary for a current UTXO reconciliation.

## Authorization boundary

Mike Belshe's public post is a challenge statement, but the cited article says it supplies no rules, deadline or referee. No formal rules of engagement or safe-harbor authorization for accessing BitGo systems has been established here. Work remains limited to public blockchain data and public cryptographic documentation.

## Activity and cost

- No BitGo systems or credentials accessed.
- No keys recovered, guessed, enumerated, or handled.
- No transaction construction or signing.
- No emails, applications, or external contact.
- No paid APIs, cloud compute, subscriptions, or QPU submissions.
- No code tests run; this is a documentation-only evidence update.

Issue: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/12
