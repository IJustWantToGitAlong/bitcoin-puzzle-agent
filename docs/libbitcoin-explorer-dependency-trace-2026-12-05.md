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
## Critical build-script finding: dependency branches were mutable

Inspection of the exact v2.0.0 release's `install.sh` materially narrows the dependency trail. Its `build_from_github` helper runs `git clone --branch $BRANCH --single-branch` and `build_all()` invokes it for:

- `libbitcoin/libbitcoin` branch `version2`
- `libbitcoin/libbitcoin-client` branch `version2`
- `libbitcoin/libbitcoin-explorer` branch `version2` (the local release tree in Travis)

The script does **not** pin a commit SHA for either dependency. It therefore documents the intended branch names and build order, but cannot by itself identify the exact source commit used to build any released binary. A branch name is mutable; treating it as a reproducible historical source pin would be incorrect.

Primary source: https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/install.sh

GitHub's current repository lookup for `libbitcoin/libbitcoin-client` returns 404, and the historical `version2` branch source could not be independently retrieved in this pass. Raw-source requests for the old `libbitcoin` branch also did not resolve through the available GitHub interface. This is a retrieval limitation, not proof that the historical code never existed.

## Updated conclusion

The evidence now establishes more than the codec-only report: the official Explorer v2.0.0 build script intended to build the 2014-era libbitcoin and libbitcoin-client `version2` branches as dependencies. But because the script clones mutable branches without commit pins and the client repository source is currently unavailable through the inspected endpoints, the exact 2014 client implementation and its wallet derivation behavior remain unverified. No deterministic key-sequence or Puzzle #71 linkage is established.

## Additional source-recovery triage: what libbitcoin-client was for

A current Bitcoin Wiki history page describes the independent v2 client as a 2014 redesign of the Obelisk client-server API, and lists its v2 dependencies as Boost, secp256k1, sodium, ZeroMQ, CZMQ, CZMQ++, and libbitcoin. Its v2 example constructs a socket stream and Obelisk codec, then requests blockchain height. This is consistent with the official Explorer install script's dependency role: the client is a network/protocol library, not evidence of an HD wallet or deterministic key-sequence engine.

This is secondary documentation and is used only to characterize the library's stated purpose; it does not replace the missing v2 source. The official chronology still confirms the v2.0.0 release group on 2014-12-13. A current GitHub organization listing shows the present public repositories but does not expose the old `libbitcoin-client` repository; the direct repository API lookup returns 404. Search-engine results also surfaced archived source mirrors for later libbitcoin-client 3.6.0, not the required 2.0.0 source. Those later sources are not substituted for the 2014 branch.

References:
- https://en.bitcoin.it/wiki/Libbitcoin_Client
- https://libbitcoin.org/versions/index.html
- https://github.com/libbitcoin

### Triage result

- The 2014 client release is historically real: VERIFIED.
- Its documented v2 role is Obelisk client-server communication: SECONDARY-SOURCE SUPPORTED.
- A wallet seed-to-master or child-key derivation implementation in that client: NOT ESTABLISHED.
- The client as a source of consecutive deterministic private keys for Puzzle #71: NO EVIDENCE.

The next recovery route remains exact historical archives, original release tarballs, dated mirrors, or authenticated repository snapshots. Do not infer v2 behavior from 3.x/4.x code. If no verifiable 2.0.0 source can be recovered, close this branch as a networking dependency rather than a demonstrated wallet-generator candidate.
