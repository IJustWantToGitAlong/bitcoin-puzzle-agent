# BitGo 100 BTC challenge — independent address verification (2026-12-20)

## Scope

This report concerns only the public BitGo / Mike Belshe challenge address:

`bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`

It is separate from Bitcoin Puzzle #71. This work is limited to public address decoding and public-source review. No keys, credentials, wallet software, signing infrastructure, or access controls were accessed.

## Independent local decode

A standalone Python implementation of the Bech32 checksum and 5-to-8 bit conversion was executed on 2026-12-20. It did not import the repository's prior address-decoding implementation.

Observed output:

- Human-readable prefix: `bc` (Bitcoin mainnet)
- Bech32 polymod: `0x1` (valid Bech32 checksum)
- Witness version: `0`
- Decoded witness program length: 32 bytes
- Witness program: `45658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`
- Derived scriptPubKey: `002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`

This matches the native v0 P2WSH construction: OP_0 followed by a 32-byte witness program. BIP-141 defines a v0 witness program of 32 bytes as P2WSH; Bitcoin Core's SegWit wallet guide documents the corresponding 34-byte scriptPubKey and SHA256 commitment to a witnessScript.

## Public-source observations and limitations

- [BIP-173](https://bitcoin.org/bip/173/) specifies Bech32 encoding for SegWit v0 witness addresses, including the `bc` mainnet prefix, witness version, checksum and bit conversion.
- [BIP-141](https://bitcoin.org/bip/141/) specifies the v0 32-byte witness program as P2WSH and explains that the witnessScript is revealed in a spending witness.
- [Bitcoin Core SegWit wallet development guide](https://bitcoincore.org/en/segwit_wallet_dev/) documents the native P2WSH scriptPubKey form `0020{32-byte-scripthash}`.
- [TFTC, December 10, 2026](https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge) reports a balance of 100.00022376 BTC as of December 10 and gives a July 31, 2026 funding time. This is a dated secondary-source report, not a December 20 live balance proof.
- [Has the Bitcoin moved?](https://hasthebitcoinmoved.com/) was opened on December 20. Its rendered page showed dashes for balance, withdrawals and last-checked time while saying it was querying the chain. It therefore did not provide a usable fresh numeric result in this review.

Accordingly, the current balance and latest UTXO set remain **unverified as of December 20** in this evidence log. No balance is inferred from the address decode.

## What the address proves — and does not prove

The decode proves that the supplied string is a valid mainnet Bech32 v0 address whose witness program is 32 bytes, yielding the P2WSH scriptPubKey above.

It does not reveal the witnessScript, multisig threshold, signers, custody arrangement, challenge rules, safe-harbor terms, or whether a particular party can authorize a spend. Those details cannot be inferred from the address alone. A P2WSH witnessScript is committed by SHA256 and ordinarily becomes visible only when spent.

No vulnerability or private-key recovery claim is made.

## Reproduction

The independent check was run as a standalone Python calculation using the BIP-173 Bech32 polymod generators and strict 5-to-8 bit conversion with padding rejection. The output values above are the actual tool execution result for this run. No repository test suite or blockchain node was run as part of this check.

## Cost and safety

No cloud compute, paid API, account, subscription, QPU, or external service was used. No emails or applications were sent. No candidate enumeration or system access was performed.
