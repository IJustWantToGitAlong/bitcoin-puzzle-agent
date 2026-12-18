# BitGo 100 BTC challenge — address decoding evidence (2026-12-18)

## Scope and safety

This note concerns only the published BitGo challenge address:

`bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`

No private keys, candidate keys, BitGo systems, credentials, signing infrastructure, or access controls were accessed. This is a local deterministic address-format decode, not a blockchain balance or UTXO query.

## Reproducible decode result

A standalone Bech32 decoder was run in the analysis environment using the BIP-173 character set, HRP expansion, checksum polymod generators, and 5-to-8-bit witness-program conversion.

Observed result:

- Human-readable prefix: `bc` (Bitcoin mainnet).
- Witness version: `0`.
- Checksum polymod: `0x1` (valid Bech32 checksum).
- Witness program length: `32 bytes`.
- Witness program: `45658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`.
- Derived scriptPubKey: `002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`.

The scriptPubKey structure is `0x00 0x20 <32-byte witness program>`: witness version 0 followed by a 32-byte program. Under BIP-141 this is the P2WSH witness-program form (SHA-256 commitment to a witnessScript). BIP-173 specifies the Bech32 encoding and witness-address conversion.

## What this establishes

**Confirmed by local decoding:** the address is a valid mainnet Bech32 v0 witness address whose 32-byte program produces the scriptPubKey above. This is consistent with P2WSH.

**Not established by address decoding:** the witnessScript, any public keys, signature threshold, actual BitGo custody policy, current balance, UTXO set, transaction history, or whether a challenge attempt has occurred. Those require independent blockchain and primary-source evidence.

A 32-byte P2WSH program is a commitment, not a reversible disclosure of the witnessScript. The address does not itself reveal a public key or signing policy.

## Freshness note

A December 14, 2026 Coin Nest report states its latest ledger check was December 13, 2026 and reported no spending as of that check. That is secondary reporting, not a raw query executed for this note. No current balance is certified here.

## Sources

1. BIP-173, *Base32 address format for native v0-16 witness outputs*: https://github.com/bitcoin/bips/blob/master/bip-0173.mediawiki
2. BIP-141, *Segregated Witness (Consensus layer)*: https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki
3. Coin Nest, December 14, 2026 report; explicitly identifies its latest ledger check as December 13, 2026: https://coinnestweb.com/2026/12/14/bitgos-100-btc-bounty-tests-custody-not-bitcoins-resistance-to-quantum-attacks/

## Reproduction boundary

The decoder result above was computed locally during this run. The compact implementation was not committed as a reusable test and has not yet been cross-checked against Bitcoin Core or a second independent Bech32 library. Treat this as a reproducible recorded result, not a completed independent test-suite acceptance criterion.
