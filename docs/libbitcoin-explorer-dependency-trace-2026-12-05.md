# Bitcoin Explorer v2.0.0 dependency trace — 5 December 2026

## Confirmed release chronology

The official libbitcoin version history dates the coordinated releases to 2014-12-13: libbitcoin 2.7.0, Bitcoin Explorer 2.0.0, and libbitcoin-client 2.0.0. The Explorer GitHub release page dates v2.0.0 to 2014-12-14 (timezone/display difference of one day).

References:
- https://libbitcoin.org/versions/index.html
- https://github.com/libbitcoin/libbitcoin-explorer/releases/tag/v2.0.0
- https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/configure.ac

## Exact dependency constraint

The v2.0.0 Explorer `configure.ac` declares `PKG_CHECK_MODULES([bitcoin_client], [libbitcoin-client >= 2.0.0])`. This is a minimum-version constraint, not an exact pin. It proves Explorer was designed to build against libbitcoin-client 2.0.0 or later, but the configure file alone does not prove the exact client build or package used by any particular binary installation.

## What the Explorer source itself does

`src/commands/mnemonic-decode.cpp` calls `decode_mnemonic(words)` and has a TODO comment to change the implementation from Electrum to BIP39. The encoder similarly calls `encode_mnemonic(seed)` and carries the same TODO. The decoder unit test maps the repeated phrase `eternity blood task` to `baadf00d` (and repeats it four times for a longer input).

These files establish an Electrum-style mnemonic codec in the pre-cutoff Explorer release. They do not show wallet initialization, seed stretching, master private-key construction, child-key derivation, sequential index traversal, or a connection to Puzzle #71.

## Revised historical status

- Electrum-style mnemonic codec in Explorer v2.0.0 before cutoff: VERIFIED.
- Coordinated libbitcoin-client 2.0.0 release before cutoff: VERIFIED by official version chronology.
- Exact client dependency version used in a specific Explorer build: NOT ESTABLISHED; configure constraint is `>= 2.0.0`.
- Exact Electrum v1 seed-to-master-key and child derivation implementation in the corresponding client 2.0.0 source: NOT YET VERIFIED in this audit.
- Puzzle #71 creator used libbitcoin/Explorer: NO EVIDENCE.

## Next bounded source task

Locate the archived libbitcoin-client 2.0.0 source release (not current `master`) and verify the implementation behind `decode_mnemonic`, `encode_mnemonic`, and any wallet key derivation APIs. Record archive hash, tag/commit, and source paths. Do not substitute current libbitcoin-system code for the 2014 source. If the exact archive cannot be obtained, leave the derivation implementation unresolved.

## Safety boundary

No mnemonic candidates, seed guesses, passphrases, private keys, scalars, or Puzzle #71 ranges were tested. No pool connection, token, range request, scan, or paid compute was used.