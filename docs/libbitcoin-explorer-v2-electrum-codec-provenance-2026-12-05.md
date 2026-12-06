# libbitcoin Explorer v2.0.0 historical Electrum boundary — 5 December 2026

## Finding

A dated, tagged release resolves part of the historical provenance question. Bitcoin Explorer v2.0.0 was published on 2014-12-14, before the 2015-01-15 cutoff. Its source includes `mnemonic-decode.cpp` and `mnemonic-encode.cpp`, both with explicit TODO comments saying the implementation is Electrum and should later change to BIP39. The decode command calls `decode_mnemonic(words)`. The release's test includes a fixed mnemonic test vector that decodes to `baadf00d`.

Primary source references:
- Release metadata and signed checksum block: https://github.com/libbitcoin/libbitcoin-explorer/releases/tag/v2.0.0 (published 2014-12-14).
- Tagged decoder source: https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/src/commands/mnemonic-decode.cpp
- Tagged encoder source: https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/src/commands/mnemonic-encode.cpp
- Tagged decoder test vector: https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/test/commands/mnemonic-decode.cpp
- v2.1.0 release metadata: https://github.com/libbitcoin/libbitcoin-explorer/releases/tag/v2.1.0 (published 2015-05-11; release notes say Electrum mnemonic support was replaced with BIP39).

## Exact scope of what this proves

- By 2014-12-14, the released Bitcoin Explorer v2.0.0 source included Electrum-style mnemonic encode/decode support.
- The implementation was described in source comments as Electrum, and a unit test locks one mnemonic-to-entropy example.
- By 2015-05-11, v2.1.0 release notes say Electrum mnemonic support had been replaced with BIP39.

## What this does not prove

- It does not prove libbitcoin Explorer v2.0.0 implemented Electrum 1.x wallet child-key derivation or a consecutive indexed key sequence.
- The inspected Explorer command only decodes/encodes mnemonic material; it does not show a wallet path, index, change branch, or deterministic child-private-key loop.
- The test vector is a format/decoder vector, not a Puzzle #71 seed, key, or creator linkage.
- It does not establish that the Puzzle #71 creator used libbitcoin, Bitcoin Explorer, Electrum, or any particular mnemonic.
- It does not resolve the dependency's exact historical implementation commit for all lower-level mnemonic/seed functions; that requires tracing the pinned libbitcoin-client/system dependency version and its source archive.

## Research disposition

Upgrade the historical-candidate status for libbitcoin Explorer's Electrum mnemonic codec from 'version-pin required / open' to 'pre-cutoff release verified for mnemonic codec'. Keep the wallet-derivation and Puzzle-link columns as unproven/none. Do not use this as a reason to guess seed phrases or run scans.

## Reproducibility boundary

No mnemonic guesses, seed material, private keys, candidate scalars, or Puzzle #71 ranges were tested. No pool account/token, range request, paid compute, or real puzzle scan was used.