# BitGo 100 BTC challenge — official roadmap context refresh — 2026-12-24

## Scope

This note concerns only the public challenge address:
`bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`

It is separate from Bitcoin Puzzle #71. Research is limited to public statements, public chain observations and public protocol documentation. No BitGo systems, credentials, signing infrastructure or access controls were accessed. No transaction was constructed or signed.

## New primary source: BitGo roadmap, December 21, 2026

BitGo published **“BitGo Quantum Readiness: A Dated Roadmap, Starting with over 115,000 BTC Already Migrated”** on 2026-12-21:

https://www.bitgo.com/resources/blog/bitgo-quantum-readiness-a-dated-roadmap-starting-with-over-115000-btc-already-migrated/

Relevant statements in the opened official page:

- BitGo says over 87% of bitcoin in its custodial wallets is at addresses whose public keys remain unexposed on-chain, with a target of 100% in Q1 2027.
- BitGo says BiT Global migrated more than 115,000 BTC on December 12, 2026, to addresses whose public keys remain unexposed.
- BitGo says it is targeting production readiness for lattice-based and hash-based post-quantum MPC signing across HSMs and SDK by the end of Q2 2027.
- BitGo says automated exposure remediation is planned for Q1 2027.
- BitGo explicitly says its exposure-mitigation tools reduce risk but do not guarantee protection against future quantum attacks; the 100% target and roadmap dates are goals, not guarantees.
- BitGo says Bitcoin has no committed timeline for native post-quantum signatures and describes its “Bitcoin Bunker Mode” work as research into protection beyond merely keeping public keys unexposed.

The announcement is a company-wide roadmap. It does **not** disclose the witnessScript, keys, threshold, custody policy, or current UTXO status for the specific 100 BTC challenge output. It must not be treated as proof of that address's signer configuration or of a vulnerability.

## Independent reporting about the challenge

Bitcoin Magazine's December 10, 2026 interview summary reports that Mike Belshe's 100 BTC challenge funds were still at the published address at that time:

https://bitcoinmagazine.com/videos/bitgo-ceo-mike-belshe-dares-anthropic-to-steal-100-bitcoin-bounty

TFTC's December 10 article likewise reports 100.00022376 BTC and describes the original July 31 funding transaction:

https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge

These are dated reports, not a December 24 raw UTXO query.

## Fresh live-page check — December 24, 2026

The public tracker page was opened on December 24:

https://hasthebitcoinmoved.com/

Its rendered page still showed placeholder dashes for balance, withdrawals and last-checked time while displaying “querying the Bitcoin blockchain”. The tracker says it uses mempool.space, but the rendered page did not provide a usable numerical response in this check.

The Blockstream address page also rendered only its JavaScript-required shell in the available text view:

https://blockstream.info/address/bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq

Therefore **no December 24 balance, UTXO count, or unspent status is asserted**. The most recent numerical evidence retained in the prior report is the December 7 snapshot at block 979,183 (100.00022376 BTC), with a separate TFTC report of the same figure as of December 10. Fresh raw UTXO data from an independently queried public node or explorer API remains necessary.

## Protocol facts and limits

The existing independent Bech32 verification report identifies the address as mainnet witness version 0 with a 32-byte witness program and a P2WSH scriptPubKey:

https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/bitgo-public-analysis-2026-12-14/docs/bitgo-independent-bech32-verification-2026-12-20.md

BIP-141 defines witness-v0 32-byte programs as P2WSH and commits to a witnessScript by SHA256:
https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki

The address does not reveal the witnessScript, public keys, signer identities, threshold, or the address-specific custody policy. A generic BitGo 2-of-3 wallet description cannot substitute for decoding the spending script of this output.

## Authorization boundary

The public invitation does not establish formal rules of engagement or safe-harbor authorization to access BitGo systems. Research remains restricted to public blockchain data, public statements and public cryptographic documentation. No exploit, intrusion, key recovery, credential access, or private-key enumeration is in scope.

## Activity and cost

- New activity: public-source review and this documentation-only evidence update.
- No code tests run; no code changed.
- No BitGo systems or credentials accessed.
- No transaction construction or signing.
- No emails, applications, external contact or account creation.
- No paid APIs, paid cloud compute, subscriptions or QPU submissions.
- No real Puzzle #71 candidate scan initiated.

Issue: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/12
