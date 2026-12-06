# Hive Web exact pre-cutoff source pin and HD child-key path — 5 December 2026

## Executive finding

The Hive Web lead has advanced from dated product documentation to a **pinned pre-funding source implementation**. The Hive Web repository commit `84438bd985fd9a6d3565c54d51da6267d80f937e`, dated 2015-01-03, is 12 days before the Puzzle #71 funding cutoff of 2015-01-15. At that exact commit, the wallet code contains the BIP39 mnemonic-to-seed flow and derives BIP32 receive/change account nodes at `m/0'/0` and `m/0'/1`.

The same commit's nested wallet package manifest declares `bip39 ^2.0.0` and `cb-wallet ^0.7.1`. The cb-wallet repository contains a matching version bump commit dated 2015-01-03, SHA `4660953898129e845de22f3c4f8f1d089128381d`. That exact cb-wallet v0.7.1 source manifest pins `bip32-utils 0.0.1` and declares `bitcoinjs-lib ^1.2.0`.

This establishes that Hive Web's documented HD wallet architecture was not merely a plan: a pre-cutoff source snapshot implements the seed and account derivation flow. It still does **not** establish that the Puzzle #71 creator used Hive Web.

## Primary source pins

### Hive Web application

Repository: https://github.com/hivewallet/hive-js

Commit: `84438bd985fd9a6d3565c54d51da6267d80f937e`
Date: 2015-01-03T04:56:34Z
Commit message: "upgrade cb-wallet (fix the balance bug)"

Pinned files:
- `app/lib/wallet/index.js`, blob `af26529d6953f7c8bda853d7567fc8c722edd9be`
- `app/lib/wallet/worker.js`, blob `1d7a93785fbc202d07f6beb8b72136cf59c6d2a3`
- `app/lib/wallet/package.json`, blob `64015f954219eaf16074e68e2912a4675d5f1496`

Source links:
- https://github.com/hivewallet/hive-js/blob/84438bd985fd9a6d3565c54d51da6267d80f937e/app/lib/wallet/index.js
- https://github.com/hivewallet/hive-js/blob/84438bd985fd9a6d3565c54d51da6267d80f937e/app/lib/wallet/worker.js
- https://github.com/hivewallet/hive-js/blob/84438bd985fd9a6d3565c54d51da6267d80f937e/app/lib/wallet/package.json

### Seed and mnemonic flow

At the pinned source:
- When creating a new wallet without an imported phrase, `secure-random.randomBuffer(128 / 8)` produces 16 bytes of initial entropy.
- The worker converts that entropy with `BIP39.entropyToMnemonic`.
- It validates the mnemonic and calls `BIP39.mnemonicToSeedHex(mnemonic)`.
- The documented BIP39 passphrase is the empty string.
- The resulting seed is passed to the wallet initialization logic.

This is consistent with the project's first-party technical specification edited 2014-07-16, which documents 12 words, empty BIP39 passphrase, and 128-bit initial entropy:
https://github.com/hivewallet/hive-js/wiki/Technical-Specs

### Exact BIP32 account path

In the pinned `app/lib/wallet/index.js`, `getAccountsFromSeed` does:

1. `bitcoin.HDNode.fromSeedHex(seed, network)`
2. `.deriveHardened(0)` — master child `m/0'`
3. `.derive(0)` — external/receive account `m/0'/0`
4. `.derive(1)` — internal/change account `m/0'/1`

This matches the first-party 2014 specification exactly.

### Child-key/address indexing

The application delegates the external and internal account nodes to `cb-wallet`.

Pinned cb-wallet v0.7.1:
- Repository: https://github.com/weilu/cb-wallet
- Version commit: `4660953898129e845de22f3c4f8f1d089128381d`
- Date: 2015-01-03T04:51:15Z
- Manifest blob: `25a5057791b348cf198f4ff8ce32eb046a9a325a`
- `index.js` blob: `1c00e93510918c4329d7ca75a1a56ca8fedb909c`
- `network.js` blob: `73bf093415f2e235547fc3d0d463da37108b0a77`

Source links:
- https://github.com/weilu/cb-wallet/blob/4660953898129e845de22f3c4f8f1d089128381d/package.json
- https://github.com/weilu/cb-wallet/blob/4660953898129e845de22f3c4f8f1d089128381d/index.js
- https://github.com/weilu/cb-wallet/blob/4660953898129e845de22f3c4f8f1d089128381d/network.js

The v0.7.1 manifest declares:
- `bip32-utils: 0.0.1`
- `bitcoinjs-lib: ^1.2.0`
- `bitcoin-tx-graph: ^4.0.3`

The cb-wallet source uses BIP32 chain discovery for each account. Its address methods derive the child at the current address count, and its private-key lookup derives the matching child index. The first fresh receive/change child is therefore index 0; subsequent children are indexed sequentially. The source's account nodes are non-hardened children, allowing sequential child derivation under each account node.

**Dependency caveat:** the Hive and cb-wallet manifests do not pin all transitive dependency versions with a lockfile. The exact npm tarball contents for `bip32-utils@0.0.1` and the resolved `bitcoinjs-lib` 1.x version used by the production deployment have not yet been independently pinned. The application's path and the cb-wallet 0.7.1 dependency declaration are pinned; do not overstate this as a fully reproducible binary build.

## What this changes in the Puzzle #71 investigation

- Hive Web existed and publicly launched in June 2014: **VERIFIED**.
- First-party technical spec documenting BIP32/BIP39 and paths dated 2014-07-16: **VERIFIED**.
- Exact Hive Web application source implementing BIP39 seed derivation and `m/0'/0`, `m/0'/1` dated 2015-01-03: **VERIFIED**.
- Exact cb-wallet v0.7.1 source and package manifest dated 2015-01-03: **VERIFIED**.
- Sequential child-index derivation under external/internal account nodes: **VERIFIED** in the pinned cb-wallet source.
- Exact dependency tarballs/fully locked build of Hive's deployed app: **NOT YET VERIFIED**.
- Puzzle #71 creator used Hive Web: **NO EVIDENCE**.
- Creator's mnemonic/entropy, account branch, start index, or whether any child sequence was truncated/masked into the 71-bit puzzle interval: **UNKNOWN**.
- Puzzle #71 key or shortcut found: **NO**.

## Why this is not yet a practical key search

Hive Web's BIP39 root is based on 128 bits of initial entropy. Its BIP32 child private keys are ordinary full-width secp256k1 scalars. Nothing in the inspected Hive code constrains child private keys to the Puzzle #71 interval `[2^70, 2^71-1]`.

A separate range-forcing transformation would still be required to reconcile the full-width BIP32 children with the puzzle's 71-bit interval. The hypothesized operation of retaining low bits and setting the top interval bit remains unproven. There is no creator-to-Hive linkage, no known root seed, and no known starting index.

The source finding justifies upgrading Hive Web as a historically plausible wallet family. It does **not** justify mnemonic guessing, seed enumeration, private-key candidate generation, or a Puzzle #71 scan. Such work would have no evidence-backed search space and would be computationally futile.

## Next bounded research gates

1. Recover and hash the exact `bip32-utils@0.0.1` package tarball and source, then verify the chain's first-child/index behavior directly.
2. Pin the exact `bitcoinjs-lib` version selected by the January 2015 dependency graph and verify its public-key serialization/address construction.
3. Recover Hive Web's dated release/deployment artifact or lock/build manifest, if one exists.
4. Search only for primary evidence connecting the puzzle creator to Hive Web, its developers, or its mnemonic/path conventions.
5. Keep the unknown 71-bit range transform as a separate hypothesis requiring creator-linked evidence or independent solved-puzzle validation.

## Safety boundary

No mnemonic candidates, entropy candidates, private keys, puzzle scalars, or Puzzle #71 ranges were generated or tested. No pool account, token, pool connection, paid compute, AWS, or paid IBM service was used.


## Dependency date clarification

The npm version-history record identifies `bip32-utils@0.0.1` as published on 2014-08-19, before the puzzle funding cutoff. This confirms the exact version named by cb-wallet v0.7.1 was historically available in time. The GitHub source repository's visible history begins with later 0.0.13/0.1.0-era source and does not currently expose a matching 0.0.1 tag/ref through the inspected connector. Therefore, availability/date is corroborated, but the exact 0.0.1 tarball source remains **not pinned**. Do not silently substitute the later 0.11.x code when describing the 0.0.1 implementation.

Source: https://www.npmjs.com/package/bip32-utils (version history; corroborated by https://licenses.dev/v/npm/bip32-utils).

Likewise, the `bitcoinjs-lib ^1.2.0` range is declared in the January 3 cb-wallet v0.7.1 manifest. The precise package version resolved by Hive's build is not fixed in a lockfile at the inspected source commit. The explicit HD path is directly established by Hive's source; the transitive implementation detail remains a reproducibility gap.

## Follow-on source audit: BIP32 implementation and compressed serialization

The first-party BitcoinJS dependency source was inspected at its exact 1.2.0 release commit:
- Repository: https://github.com/bitcoinjs/bitcoinjs-lib
- Commit: `cfcfe59520f1c24d6b1174dbf769d778a5484fce`, dated 2014-10-15.
- `src/hdnode.js` blob: `9f0828e2ca3ea6faf61bd0bd4964364091d8fea2`
- `src/ecpubkey.js` blob: `e2b25bc03726ca2c9a328ddff86056f854c69d01`
- `src/eckey.js` blob: `501384dcd290bae3530fe56bf1b3016ecb69f4f4`

Source:
- https://github.com/bitcoinjs/bitcoinjs-lib/blob/cfcfe59520f1c24d6b1174dbf769d778a5484fce/src/hdnode.js
- https://github.com/bitcoinjs/bitcoinjs-lib/blob/cfcfe59520f1c24d6b1174dbf769d778a5484fce/src/ecpubkey.js

The inspected source requires BIP32 seeds of 16–64 bytes, computes the master node with HMAC-SHA512 keyed by `Bitcoin seed`, and implements BIP32 CKD. Normal-child derivation serializes the parent public key plus big-endian child index; hardened derivation uses 0x00 + private scalar + index. Private child derivation is additive modulo curve order; public derivation is point addition. The HDNode constructor sets compressed=true for both private and public nodes, and ECPubKey.getAddress() computes HASH160 of that compressed serialization.

This verifies that BitcoinJS 1.2.0 produces compressed secp256k1 public-key P2PKH addresses, matching the puzzle's compressed-key address format at the implementation level. However, cb-wallet declares `bitcoinjs-lib ^1.2.0`, not an exact pin, and no lockfile or deployed bundle was recovered. The 1.2.0 source is a verified pre-cutoff implementation satisfying the declared range, not proof of the exact deployed version.

## Bounded historical source gap: bip32-utils 0.0.1

Package version-history evidence reports `bip32-utils@0.0.1` published 2014-08-19. cb-wallet v0.7.1 declares the exact string `0.0.1` (no semver range). The accessible GitHub source history begins at 0.0.13 (2014-10-23), so the exact 0.0.1 tarball/source is still not recovered.

The dated 0.0.13 source snapshot, commit `e3c73e18dcf618763e84120f3853b47669157efe`, contains `discovery(hdNode, gapLimit, queryCb, done)`, deriving `hdNode.derive(k)) from k=0 upward, plus an AddressIterator that likewise begins at index 0 and increments sequentially. This demonstrates the package's documented role in that period, but 0.0.13 must not be substituted as if it were the exact 0.0.1 source installed by cb-wallet.

Version chronology: https://licenses.dev/v/npm/bip32-utils

## Revised confidence
- Hive Web Jan 3 2015 BIP39 seed-to-account flow and paths: **VERIFIED**.
- cb-wallet v0.7.1 sequential child derivation: **VERIFIED** in its source.
- BitcoinJS 1.2.0 BIP32 CKD and compressed-key HASH160: **VERIFIED** in pre-cutoff source.
- Exact bip32-utils 0.0.1 tarball: **NOT YET VERIFIED**.
- Exact deployed BitcoinJS resolution and Hive bundle: **NOT YET VERIFIED**.
- Puzzle creator used Hive Web: **NO EVIDENCE**.
- Puzzle-specific 71-bit range transform: **UNKNOWN**.

## BIP39 library source pin

Hive's January 3, 2015 nested wallet manifest declares `bip39 ^2.0.0`. Upstream BIP39 v2.0.0 source was recovered:
- Repository: https://github.com/bitcoinjs/bip39
- Commit: `dea9bf2b0b316696262f8254add1de82d0a88dc4`, dated 2014-09-24.
- `package.json` blob: `7c8256ce6fcdf3057f27880cda025095b60c77bb`
- `index.js` blob: `9368b6c47d21abc6373f53b77d7131151607dfca`
- Source: https://github.com/bitcoinjs/bip39/blob/dea9bf2b0b316696262f8254add1de82d0a88dc4/index.js

The exact v2.0.0 source implements `mnemonicToSeed(mnemonic, password)` with PBKDF2-SHA512, 2,048 iterations, and a 64-byte output. Its salt is `mnemonic` plus the supplied password; an omitted password is treated as empty. `mnemonicToSeedHex` hex-encodes that seed. Entropy conversion/checksum validation are included, and default mnemonic generation strength is 128 bits using Node `crypto.randomBytes` unless a custom RNG is supplied.

Hive's worker calls `mnemonicToSeedHex(mnemonic)` with no second argument. Hive's own creation code explicitly requests 16 bytes of entropy and passes it to `entropyToMnemonic`, giving a 12-word phrase. Thus the source-level default passphrase is empty. BIP39 2.0.0 was published 2014-08-17, before the Hive source snapshot and puzzle cutoff; Hive's caret range `^2.0.0` means the exact deployed 2.x tarball is still not pinned.

Chronology: https://javascripts.com/packages/bip39/

Assessment: BIP39 v2.0.0 seed parameters and default empty passphrase are **VERIFIED** in pre-cutoff source; Hive's call site and 128-bit entropy are **VERIFIED**; exact BIP39 tarball resolved by Hive's build is **NOT YET VERIFIED**.

## Hive Web application package and build boundary

The same pinned Hive Web commit has a root package manifest and build script:
- Root `package.json` blob: `c5c3ca52482660a11da09f67f2deada40941ac38`
- `build.js` blob: `4e621c4aa1621c7e6d4ab49cc59ec61871dc984d`
- `tasks/scripts.js` blob: `4c8f86db6ff59049476d8f0f5e53585ab02ca771`
- `tasks/util.js` blob: `f966163cf27d9add5fa68e6366eaaf1631c1f295`

Source:
- https://github.com/hivewallet/hive-js/blob/84438bd985fd9a6d3565c54d51da6267d80f937e/package.json
- https://github.com/hivewallet/hive-js/blob/84438bd985fd9a6d3565c54d51da6267d80f937e/tasks/util.js

The root package also declares `bitcoinjs-lib ^1.2.0`, `browserify ^6.3.2`, and `secure-random ^1.1.1`. The build task Browserifies `app/application.js` into `build/assets/js/application-<language>.js`, applying the `ractify` transform and `uglifyify` only when `NODE_ENV=production`. This shows how the wallet source would be bundled into the web application.

The pinned repository tree does not contain the generated application bundle or an npm lock/shrinkwrap file. Therefore, this source snapshot establishes the build recipe and declared dependency ranges, but not the exact byte-for-byte deployed bundle or resolved dependency graph. The app root and cb-wallet both declare BitcoinJS `^1.2.0`; that still does not pin the resolved package release.

The next Hive repository commit after the wallet source snapshot on Jan 3 only bumps the app version from 0.3.2 to 0.3.3. The inspected commit-search window from Jan 3 through Jan 15 found no subsequent Hive Web wallet/seed/path change. This is a bounded repository-history check, not proof of what was deployed on every date.

## Creator statement provenance and identity boundary

The original BitcoinTalk thread was re-opened for source-level context:
https://bitcointalk.org/index.php?topic=1306983.msg18765941

On 2017-04-27, the forum account `saatoshi_rising` posted that it was the creator and described the keys as consecutive deterministic-wallet keys with a leading `000...0001` mask to set difficulty. The same account said it would move funds from the unused 161–256 portion into the remaining puzzle range. A later thread post on 2017-07-11 reports that the 161–256 funds were moved as promised.

This later fund movement is corroborating circumstantial evidence that the account had access to the relevant puzzle funding, but the forum post is not a cryptographic signature over a message, and the transaction does not identify the wallet software. The public account handle is not a verified real-world identity. No evidence was found linking `saatoshi_rising` to Wei Lu, Hive Web, or the Hive/cb-wallet developers.

Therefore:
- Creator's stated high-level construction (consecutive deterministic-wallet keys plus a leading-bit difficulty mask): **ATTRIBUTED TO THE SELF-CLAIMED CREATOR ACCOUNT; CIRCUMSTANTIALLY CORROBORATED BY LATER FUND MOVEMENT**.
- Exact deterministic wallet, seed, account path, starting index, byte order, and exact mask operation: **UNKNOWN**.
- Link from creator account to Hive Web/Wei Lu: **NO EVIDENCE**.

This reinforces the need to keep the Hive lead as a historically plausible implementation candidate, not a creator attribution. Do not use the forum statement to infer the exact wallet or enumerate seeds.


## Follow-on recovery attempt: exact bip32-utils 0.0.1 archive

A further provenance check compared the npm version chronology with the package's public source/CI history:

- The package version-history index lists `0.0.1` as published 2014-08-19, confirming the version existed before the puzzle funding cutoff: https://licenses.dev/v/npm/bip32-utils
- The bitcoinjs/bip32-utils repository's Coveralls project page says the repository was added to Coveralls on 2014-10-05 and exposes historical CI branches/builds beginning at 0.0.13; the visible version branches include 0.0.13, 0.0.14, and 0.0.15, but no 0.0.1 branch: https://coveralls.io/github/bitcoinjs/bip32-utils
- GitHub code search across the accessible public index did not locate a separately preserved 0.0.1 source copy. The current GitHub repository search result and its accessible source history still lead to later package code, not a verifiable 0.0.1 snapshot.
- Direct retrieval attempts against the npm registry, unpkg, and jsDelivr endpoints were inaccessible in this research environment; this is an access limitation, not evidence that the tarball is missing or invalid.

This is a bounded negative result. It narrows the public-source trail but does not establish that 0.0.1 behaved differently from 0.0.13, nor that it behaved the same. The 0.0.13 sequential-index implementation remains an adjacent-version clue only. Exact 0.0.1 chain implementation, package integrity hash, and dependency tarball remain **UNVERIFIED**.

The next useful path is an independently archived npm metadata/tarball copy (for example, a dated package cache, Software Heritage snapshot, or a reproducible archived Hive build artifact). Until one is recovered, do not claim exact package internals.


## Critical dependency/API compatibility correction — exact 0.0.1 source recovered

The exact `bip32-utils@0.0.1` source commit was recovered from the upstream repository history, resolving the earlier archive gap at the Git-source level:

- Upstream repository: https://github.com/bitcoinjs/bip32-utils
- Commit: `cd428afda841507f8e57b877635696abe141d71e`
- Commit date: 2014-08-19T03:53:21Z
- Commit message: `package: renamed to bip32-utils`
- `package.json` blob: `4a0e390af6c64bc0771a7e5e5f2d7a2ea4298a4c`
- `index.js` blob: `6a5d464b537603ea66d0305944c8b074e9293e40`

The package manifest at that commit says `name: bip32-utils`, `version: 0.0.1`, and `main: ./index.js`. The exact entry point is a direct function export (`module.exports = function(hdNode, blockchain, gapLimit, done) { ... }`). It derives children starting at `k = 0`, sequentially calls `hdNode.derive(k)`, queries the supplied blockchain object, and applies a gap counter. It does **not** export an object with a `.discovery` property.

This creates a concrete API mismatch with the pinned cb-wallet v0.7.1 source:
- cb-wallet v0.7.1 manifest blob `25a5057791b348cf198f4ff8ce32eb046a9a325a` declares the exact dependency string `"bip32-utils": "0.0.1"`.
- cb-wallet `network.js` blob `73bf093415f2e235547fc3d0d463da37108b0a77` does `var discover = require('bip32-utils').discovery` and calls `discover(account, 5, queryCb, done)`.
- With the recovered 0.0.1 entry point, `.discovery` is undefined. Its direct-export function also has a different callback/API signature. Taken literally, the pinned cb-wallet manifest and source do not form a compatible dependency pair.

The upstream bip32-utils history helps date the API transition:
- At commit `5515e4da4a66dfc1a1a048aaf6de44f846a3b2c7`, the package manifest says version `0.0.8` and `main: ./src/index.js`. That entry point exports an object with `Account`, `AddressIterator`, and `discovery`; the discovery function has the named API cb-wallet expects.
- Commit `751744e25cb265e732b96055e2cad4a2b6433b30` (2014-10-05) is an API-era source change and is after the 0.0.1 source snapshot.
- On 2015-07-12, Wei Lu's cb-wallet commit `6ad7cf62c9908aa3ef95c71918fdabde4792b478` explicitly says `upgrade bip32-utils to latest`. Its diff changes the dependency from exact `0.0.1` to `^0.4.2`, changes the import to `var bip32utils = require('bip32-utils')`, creates `new bip32utils.AddressIterator(account)`, and calls `bip32utils.discovery(iterator, 5, ...)`. This is direct evidence that the later cb-wallet integration was updated to the newer API.

**Interpretation:** the exact 0.0.1 source is now pinned in Git, but the exact npm tarball bytes and integrity digest have not been independently recovered. More importantly, Hive's Jan 3 2015 source snapshot has an unresolved dependency/API inconsistency: the declared exact version 0.0.1 does not expose the API its cb-wallet code invokes. Possible explanations include a stale/incorrect manifest, a different dependency artifact in the deployed build, or a source state that was not runnable as pinned. The current evidence does not decide among these.

Therefore revise the earlier confidence statement:
- Hive Web's BIP39 flow and declared BIP32 account paths in application source: **VERIFIED**.
- cb-wallet's intended sequential child-index behavior in its own source: **VERIFIED**.
- Compatibility of cb-wallet v0.7.1 with its declared `bip32-utils@0.0.1` dependency: **CONTRADICTED BY THE RECOVERED UPSTREAM API SOURCE**.
- Exact deployed Hive dependency graph/bundle and whether a different compatible package was deployed: **UNKNOWN**.
- A working pre-cutoff Hive Web wallet using this exact dependency pair: **NOT ESTABLISHED**.
- Puzzle creator used Hive Web: **NO EVIDENCE**.

This correction lowers Hive Web from a verified working implementation candidate to a documented wallet design/source candidate with a material dependency inconsistency. It does not erase the documented BIP32/BIP39 design or establish that Hive could not have run with another dependency graph. No seed/key search is justified.


## Follow-on: Hive app package boundary and later integration repair

The parent `hive-js` repository snapshot at `84438bd985fd9a6d3565c54d51da6267d80f937e` (2015-01-03) contains `app/lib/wallet/package.json` as a first-party local package. Its manifest (blob `64015f954219eaf16074e68e2912a4675d5f1496`) declares `bip39: ^2.0.0`, `cb-wallet: ^0.7.1`, and `webworkify: ^1.0.0`.

The app's `app/lib/wallet/index.js` (blob `af26529d6953f7c8bda853d7567fc8c722edd9be`) imports `Wallet = require('cb-wallet')`, derives the account node as `m/0'/0` and `m/0'/1`, and passes these account nodes to the cb-wallet constructor. Its worker (blob `1d7a93785fbc202d07f6beb8b72136cf59c6d2a3`) uses `bip39.entropyToMnemonic`, validates the mnemonic, and calls `mnemonicToSeedHex(mnemonic)` with no passphrase argument.

This confirms cb-wallet was not an unrelated package: the Hive Web app's own nested wallet package explicitly depended on it. The exact cb-wallet 0.7.1 source snapshot at `weilu/cb-wallet` commit `4660953898129e845de22f3c4f8f1d089128381d` declares `bip32-utils: 0.0.1` and its `network.js` calls `.discovery`; the exact 0.0.1 upstream package entry point is a direct function export, not an object with `.discovery`. Thus the incompatibility is present across the pinned source manifests/call sites.

The source build recipe is explicit: root `hive-js` `package.json` runs `aperture link && node ./build.js build`; `tasks/scripts.js` Browserifies `app/application.js` into `build/assets/js/application-<language>.js`; `tasks/util.js` applies `ractify`, and applies `uglifyify` only when `NODE_ENV=production`. The Jan 3 recursive Git tree contains source and build scripts but no generated `build/assets/js/application-*.js`, no package lock/shrinkwrap, and no recorded release artifact. The Procfile runs `aperture link && npm start`; README describes a Heroku deployment flow, but no deployment artifact or exact Heroku build log was recovered.

A later first-party Hive app change gives a useful date boundary: commit `640601d3945ee3928a99266f43993f834c495300` (2015-08-16) is titled `upgrade cb-wallet` and changes the nested wallet dependency from `cb-wallet ^0.10.2` to `^0.10.4`. The cb-wallet repository's July 12, 2015 update explicitly migrated its `bip32-utils` dependency from exact `0.0.1` to `^0.4.2` and changed to the new `AddressIterator`/named `discovery` API. These later updates demonstrate that the integration evolved, but do not prove what dependency tarball or bundle was deployed in January.

**Updated confidence:** Hive Web's app-level BIP39 seed flow and declared BIP32 paths are directly verified in first-party source. The Jan 2015 declared source dependency chain is API-inconsistent if npm resolves the exact public `bip32-utils@0.0.1` implementation. The deployed app's resolved dependency graph and generated bundle remain unavailable, so we cannot conclude the public production service was broken solely from the repository snapshot. The safest description is **source-level dependency mismatch; production resolution unresolved**. This further weakens Hive Web as a concrete working implementation candidate and still supplies no link to Puzzle #71's creator.
