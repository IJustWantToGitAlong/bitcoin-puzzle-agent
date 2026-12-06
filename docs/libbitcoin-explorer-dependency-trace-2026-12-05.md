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

## Adjacent historical check: BX v2 random-number policy (dated 2014-12-11)

A dated Bitcoin Explorer wiki revision titled "Random Numbers" (edited 2014-12-11, immediately before the v2.0.0 release) says the old SX pattern of commands internally invoking a pseudo-random generator was deliberately removed because weak RNG use could create cryptographic weakness. It says BX commands requiring randomness instead accept that value as an argument; the `seed` command was the convenience exception and the only command that generated randomness. The page gives a default/minimum seed length of 128 bits and an example `bx seed 256`.

This is a significant negative result for a simple "BX v2 generated a long sequence of wallet keys from an internal weak PRNG" theory: the documented v2 design moved randomness responsibility to the caller for commands that needed it. The `seed` command remains an avenue worth understanding, but a single entropy-generation command is not evidence of an indexed deterministic wallet or a sequence of consecutive private keys. It also does not establish the entropy quality of every historical build or platform.

Primary dated source:
- https://github.com/libbitcoin/libbitcoin-explorer/wiki/Random-Numbers/1d49c0343805230ce82fd4c834945cd9d40e1887

Current official documentation explains that the former `pseudo_random`/later `maybe_random` helper was not guaranteed to be cryptographically random and was intended for ephemeral values, not wallet seeds; it also notes a historical MinGW `std::random_device` implementation that seeded MT with a fixed value. This is useful context, but the current page's explanation is not by itself proof of the exact implementation in the December 2014 v2.0.0 binary:
- https://libbitcoin.org/architecture/system/crypto.html

A developer interview also describes the SX-to-BX change as removing implicit computer-sourced randomness from commands and consolidating seed generation into an explicit command. This is corroborative retrospective context, not a substitute for the dated v2 wiki:
- https://bitcoin-takeover.com/transcripts/eric-voskuil-libbitcoin-bitcoin-culture/

### Revised assessment

- BX v2.0-era policy discouraged implicit PRNG use by key/crypto commands: VERIFIED by dated project wiki.
- The `bx seed` convenience command generated entropy on request: VERIFIED by same wiki.
- Exact 2014 implementation and entropy source behind `bx seed`: NOT YET VERIFIED in this report.
- BX v2 as a deterministic indexed wallet-key generator: NO EVIDENCE.
- BX v2's internal pseudo-random sequence as a Puzzle #71 source: DOWNGRADED; no evidence that the relevant key-generation commands consumed such a sequence internally.

Do not test candidate seeds or PRNG outputs from this finding. The next bounded check is to recover the exact v2.0.0 source for the `seed` command and its entropy implementation, then close this line if it only generates caller-supplied entropy without a deterministic wallet sequence.


## Correction and consolidation: exact v2.0.0 source recovered

A separate source audit in `docs/libbitcoin-explorer-v2-hd-wallet-source-audit-2026-12-05.md` has now recovered and pinned the exact Explorer v2.0.0 command sources and tests. This supersedes the earlier statements in this report that the wallet-derivation implementation remained unverified or that the client dependency was the only plausible key-derivation lead. Those statements reflected an incomplete source pass and should not be read as the current project conclusion.

Directly inspected tagged source confirms:

- `hd-new.cpp` takes caller-provided seed bytes, enforces the minimum seed size, and constructs an `hd_private_key` master key.
- `hd-private.cpp` computes the child position (adding the hardened offset when requested) and calls `secret.generate_private_key(position)`.
- The companion `hd-public.cpp` supports public/private child derivation subject to the hardened-child restriction.
- The v2.0.0 tests include BIP32 master and child derivation vectors.
- `seed.cpp` calls `new_seed(bit_length)`; tagged `utility.cpp` shows `new_seed` delegates to `random_fill`, which seeds `std::default_random_engine` from `std::random_device` and fills bytes with `engine() % 255`.

This resolves the bounded source question: Explorer v2.0.0 did include a BIP32 deterministic indexed wallet derivation implementation before the Puzzle #71 funding date. The `seed` command is a separate root-entropy convenience path; it is not the deterministic child-key sequence itself. The seed helper's historical entropy quality is platform-dependent and not established as cryptographically strong by the source alone.

### Current disposition

- Explorer v2.0.0 BIP32 master-key construction and indexed private/public child derivation: **VERIFIED**.
- Pre-release SX predecessor HD seed and indexed child derivation: **VERIFIED** in the companion source audit.
- Libbitcoin/SX/BX as a historically plausible wallet family for the creator's wording: **UPGRADED**.
- Creator used this software, seed, path, branch, or index sequence: **NO EVIDENCE**.
- Exact scalar range transform and compressed-key serialization match: **UNKNOWN**.

BIP32's existence is not a solution shortcut. Its child private keys are full-width scalars; the puzzle interval still requires a separate, unverified transform. The public creator statement does not identify Libbitcoin or BIP32 uniquely. No seed guessing, mnemonic enumeration, private-key derivation for a puzzle candidate, or Puzzle #71 scan is justified by this historical capability finding.

Primary pinned source references and blob SHAs are catalogued in the companion audit:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/main/docs/libbitcoin-explorer-v2-hd-wallet-source-audit-2026-12-05.md
