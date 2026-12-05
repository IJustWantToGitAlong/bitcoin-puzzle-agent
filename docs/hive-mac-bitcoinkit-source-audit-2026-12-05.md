# Hive Mac / BitcoinKit source audit for Puzzle #71

Date: 5 December 2026
Scope: archived `hivewallet/hive-mac` repository and its pinned BitcoinKit submodule (`285cd3a01c5d8f4c96504bec1cec9482ddc0a7b5`). This is a source audit, not an execution of the historical macOS application.

## Executive finding

The archived Hive Mac application delegates wallet operations to BitcoinKit. In the exact BitcoinKit commit pinned by Hive, `BitcoinManager.createWallet` constructs one `new ECKey()` and adds that one key to the wallet. The public API exports the wallet's private key by selecting `wallet.getKeys().get(0)`; the main wallet address also comes from that first key. The audited manager source contains one `new ECKey()` call and one `wallet.addKey(...)` call, with no `addKeys(...)` bulk-generation path.

This is strong negative evidence against Hive Mac as a source for a sequence of hundreds of generated keys or a deterministic HD child sequence. It is not evidence against every unrelated product called Hive, nor does it establish that the puzzle creator used or did not use Hive.

## Source-level observations

### 1. Product and dependency identity

The archived Hive Mac README identifies it as a macOS Bitcoin wallet and documents the BitcoinKit submodule. The `.gitmodules` entry points to `hivewallet/BitcoinKit`; the repository tree pins that submodule at commit `285cd3a01c5d8f4c96504bec1cec9482ddc0a7b5`.

Hive Mac source: https://github.com/hivewallet/hive-mac

Pinned submodule entry: https://github.com/hivewallet/hive-mac/blob/master/.gitmodules

BitcoinKit pinned commit: https://github.com/hivewallet/BitcoinKit/tree/285cd3a01c5d8f4c96504bec1cec9482ddc0a7b5

### 2. Wallet creation

In `BitcoinManager.createWallet`, the code creates a `Wallet`, constructs a single `ECKey privateKey = new ECKey()`, and calls `wallet.addKey(privateKey)`. The source file has exactly one `new ECKey` occurrence and one `addKey(` occurrence. No loop creates a run of keys.

Source: https://github.com/hivewallet/BitcoinKit/blob/285cd3a01c5d8f4c96504bec1cec9482ddc0a7b5/BitcoinJKit/java/bitcoinkit/src/main/java/com/hivewallet/bitcoinkit/BitcoinManager.java

### 3. Export and address selection

`exportPrivateKey` obtains `wallet.getKeys().get(0)` and returns that key's WIF plus creation timestamp. `getWalletAddress` also selects `wallet.getKeys().get(0)`. The public Objective-C header describes export as exporting the wallet's private key (singular).

Sources:
- https://github.com/hivewallet/BitcoinKit/blob/285cd3a01c5d8f4c96504bec1cec9482ddc0a7b5/BitcoinJKit/java/bitcoinkit/src/main/java/com/hivewallet/bitcoinkit/BitcoinManager.java
- https://github.com/hivewallet/BitcoinKit/blob/285cd3a01c5d8f4c96504bec1cec9482ddc0a7b5/BitcoinJKit/HIBitcoinManager.h

### 4. Product scope

Hive's README says it is an OSX application and its archived repository is unmaintained. This audit concerns the Hive Mac app plus the exact BitcoinKit commit pinned by it. Hive iOS, Hive Android, Hive JS, and other unrelated projects are separate codebases and are not covered by this result.

## Relevance to Puzzle #71

- **Hundreds of keys from one wallet:** no supporting code found in the pinned BitcoinKit manager; it creates and exposes one key.
- **Consecutive HD children:** no HD derivation path or bulk child-key generation was found in the audited manager. The inspected create path is a single standalone `new ECKey()`.
- **Export ordering:** not a useful clue here; the API exports only the first key.
- **RNG weakness:** this audit does not inspect the internal implementation of the bitcoinj `ECKey()` constructor or prove the security of the underlying Java runtime. No RNG flaw has been established.
- **Attribution:** no creator-linked Hive wallet, backup, source artifact, or other primary evidence has been found.

## Decision

Remove Hive Mac from the active candidate list for a many-key deterministic-source hypothesis. Reopen only if primary evidence points to a different Hive product/build, a modified BitcoinKit fork, or a creator-controlled artifact that contradicts the inspected source.

This is a higher-confidence negative result for the exact audited Hive Mac + BitcoinKit snapshot than the MultiBit Classic result for HD derivation: the inspected Hive manager creates one key and exports only that first key. It is still a product-scope result, not a universal claim about all Hive-branded wallets.

No private key was recovered. No candidate interval was searched. No funds were moved or transactions broadcast.