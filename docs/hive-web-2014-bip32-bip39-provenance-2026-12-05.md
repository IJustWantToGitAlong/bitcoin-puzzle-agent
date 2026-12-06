# Hive Web 2014 BIP32/BIP39 provenance audit — 5 December 2026

## Executive finding

A stronger pre-cutoff deterministic-wallet candidate has been identified: **Hive Web**. Unlike the separately audited Hive Mac / BitcoinKit desktop path, Hive Web's own technical specification was edited on **2014-07-16** and explicitly documents BIP32 and BIP39 support, 12-word phrases, 128-bit initial entropy, and sequential receive/change child paths.

This makes Hive Web a concrete pre-2015 implementation family capable of producing consecutive indexed deterministic wallet keys. It does not connect Hive to Puzzle #71's creator, and it does not reveal the seed or the puzzle's range transform.

## Primary dated source

Hive Web's official GitHub wiki page, "Technical Specs", shows:
- Page edited by Wei Lu on 2014-07-16.
- BIP32 external account path: `m/0'/0`.
- BIP32 internal account path: `m/0'/1`.
- BIP39: 12 words, empty passphrase, 128-bit initial entropy.
- BIP44: explicitly marked "not compatible".
- The BIP39 implementation is linked to `weilu/bip39`.

Primary source:
https://github.com/hivewallet/hive-js/wiki/Technical-Specs

This is direct project documentation dated before the 2015-01-15 Puzzle #71 funding transaction.

## Independent contemporaneous corroboration

Contemporaneous coverage reports:
- Hive Web launched on 2014-06-24 as an HTML5 web wallet and advertised BIP32 and BIP39 support.
- Hive's product lineup included the Mac, Android, and web wallet variants; do not conflate their codebases or key-generation paths.

Sources:
- https://www.coindesk.com/markets/2014/06/24/hive-adds-litecoin-support-with-new-web-wallet
- https://www.coindesk.com/markets/2014/06/27/how-hives-new-web-wallet-attacks-bitcoin-adoption-roadblocks

A later March 2015 discussion in MultiBit HD issue #445 independently identifies Hive's receiving derivation as `m/0'/0`, with receive children indexed below that path. This is corroborative path evidence but post-cutoff; the dated Hive wiki is the pre-cutoff proof:
https://github.com/Multibit-Legacy/multibit-hd/issues/445

## Why this matches the creator's generic description

The creator-attributed 2017 statement describes consecutive keys from a deterministic wallet. Hive Web's documented external account path `m/0'/0` provides a natural sequential child-index chain (receive addresses under that account). This is a better literal fit to "consecutive keys" than a wallet that only generates unrelated random EC keys.

The project documentation also distinguishes receive and change chains, so any exact reconstruction would have to know which branch the creator used and the first child index. The published spec establishes the wallet's layout, not which branch/index sequence was used for the puzzle.

## Important limitations

- Hive Web's pre-cutoff BIP32/BIP39 capability: **VERIFIED** by dated first-party project documentation.
- Hive Web's exact documented paths and initial entropy length: **VERIFIED**.
- Hive Web was publicly launched before the cutoff: **CORROBORATED** by contemporaneous June 2014 coverage.
- The exact historical production JavaScript dependency/source implementation and commit hash used by the deployed Hive Web build: **NOT YET PINNED** in this audit.
- Hive Web used by the Puzzle #71 creator: **NO EVIDENCE**.
- Creator's seed, mnemonic, passphrase, branch, starting index, or scalar transform: **UNKNOWN**.
- Whether the creator used the same compressed public-key serialization as the puzzle address: **UNKNOWN**.

BIP32/BIP39 compatibility and a sequential address chain do not imply a weakness or recoverable seed. The wallet's deterministic children are designed to be computationally unpredictable without the root material. The unknown transformation from source-wallet key to puzzle scalar remains a separate obstacle.

## Distinction from the existing Hive Mac audit

The existing `hive-mac-bitcoinkit-source-audit-2026-12-05.md` examines the macOS desktop app and its BitcoinKit integration, including a manager path that exports only a first key. That finding must not be generalized to Hive Web. Hive Web is a separate HTML5 product with its own 2014 BIP32/BIP39 technical specification and `hive-js` repository.

## Research disposition and next gate

Promote **Hive Web** to the pre-cutoff historical candidate list for source/provenance review, alongside Libbitcoin/SX/BX BIP32, Electrum 1.x, and Armory. Keep it at historical-capability status only.

Next bounded source gate: recover the exact pre-cutoff Hive Web release commit/build and its bundled wallet derivation library, then pin:
1. mnemonic-to-seed implementation and passphrase handling;
2. master-key derivation;
3. exact child derivation implementation and child index base;
4. compressed/uncompressed public-key serialization;
5. whether any code path bulk-generates a sequence or merely derives requested addresses on demand.

Do not guess mnemonics, passphrases, seeds, or run Puzzle #71 scans from this finding.

## Safety and reproducibility boundary

No mnemonic candidates, seed candidates, private keys, puzzle scalars, or Puzzle #71 ranges were generated or tested. No pool account, token, pool connection, paid compute, AWS, or paid IBM service was used.
