# BitGo 100 BTC challenge — public-source refresh (2026-12-22)

## Scope

This note concerns only the public BitGo / Mike Belshe challenge address:

`bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`

It is separate from Bitcoin Puzzle #71. Research was limited to public reporting, public Bitcoin documentation, and the public status page. No BitGo systems, credentials, signing infrastructure, or access controls were accessed. No transaction construction, key recovery, or candidate enumeration was performed.

## Freshness check performed 2026-12-22

### Public status page

The page [Has the Bitcoin moved?](https://hasthebitcoinmoved.com/) was retrieved on 2026-12-22. Its rendered page said it was querying the Bitcoin blockchain, but showed dashes for balance, USD value, withdrawals, and last-checked time. Therefore it did not supply a usable live balance or current UTXO result in this check.

Source: https://hasthebitcoinmoved.com/

### Dated secondary reporting

TFTC's article [BitGo CEO Puts 100 BTC On-Chain and Dares Anthropic to Take It](https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge), published 2026-12-10, reports 100.00022376 BTC as of December 10, 2026. The article attributes the balance to a mempool.space lookup and describes the funding transaction as landing July 31, 2026 at 17:07 UTC in block 960,438.

This is a dated secondary-source report. It is not an independently retrieved December 22 balance, and this report does not extend its timestamp to the present.

Source: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge

## Address/script interpretation

The independent Bech32 decode recorded in [the 2026-12-20 verification report](bitgo-independent-bech32-verification-2026-12-20.md) gives:

- HRP: `bc` (mainnet)
- Witness version: `0`
- Witness program: 32 bytes
- ScriptPubKey: `002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`

Bitcoin Core's Segregated Witness wallet guide states that native P2WSH uses a 34-byte scriptPubKey beginning `OP_0 0x20`, and that its 32-byte program is SHA256 of the witnessScript: https://bitcoincore.org/en/segwit_wallet_dev/ (native P2WSH section).

Bitcoin Core's interpreter source independently describes witness-v0/32-byte as P2WSH and checks SHA256(witnessScript) against the program: https://doxygen.bitcoincore.org/interpreter_8cpp_source.html (VerifyWitnessProgram).

Thus the address format establishes a native P2WSH commitment. It does not disclose the witnessScript, public keys, threshold, signer identities, wallet type, or the address-specific custody policy. Generic BitGo product descriptions or media assertions about 2-of-3 custody do not prove the configuration of this particular output.

## Confirmed / unverified separation

**Confirmed by address decoding and protocol documentation**
- The supplied string decodes as a mainnet Bech32 witness-v0 address with a 32-byte witness program.
- The resulting output type is P2WSH.
- P2WSH commits to a witnessScript by SHA256; the address alone does not reveal that script.

**Reported, not independently re-established as of this check**
- TFTC reports 100.00022376 BTC as of 2026-12-10.
- The challenge is described publicly as a BitGo multisignature wallet.

**Unverified as of 2026-12-22**
- Current UTXO set, current balance, current number of unspent outputs, and whether any outgoing spend has occurred since the dated reporting.
- The actual witnessScript, signing threshold, keys, and address-specific BitGo policy.
- Formal challenge rules, safe-harbor terms, deadline, referee, and authorization to test BitGo systems.

## Conclusion and limits

No current balance or “still unspent” claim is made from this check. The status page did not render numeric blockchain data, and the direct public Esplora API endpoints were not retrievable through the available web reader. A fresh UTXO conclusion requires a successful raw public explorer/API response or independently operated Bitcoin node, neither of which was obtained here.

No vulnerability is asserted. Public invitation alone is not formal authorization to access BitGo or third-party systems.

## Cost and activity

- Cloud compute, paid APIs, subscriptions, QPU jobs: none.
- Emails, applications, or external contact: none.
- BitGo systems or credentials accessed: none.
- Private-key enumeration or candidate search: none.
- Tests: no code tests were run for this documentation-only source refresh.
