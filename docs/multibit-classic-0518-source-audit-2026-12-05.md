# MultiBit Classic 0.5.18 source audit for Puzzle #71

Date: 5 December 2026
Scope: historical source snapshot prepared for the 0.5.18 release (commit `10b73742576cd43b50157ffcbee99af6acdff5a2`, 23 April 2014), not a runtime test of the released installer.

## Executive finding

MultiBit Classic is not a hierarchical deterministic (HD) wallet. The source snapshot shows that it creates individual `ECKey` objects when creating a wallet and when a user requests additional receiving addresses. Its bulk-address dialog can create a user-selected number of addresses in a loop, but each loop iteration calls `new ECKey()` rather than deriving a child from a common master key.

This makes MultiBit Classic a poor fit for the specific hypothesis that Puzzle #71 was made from a consecutive HD child-key sequence. It remains a conceivable source of many individually generated keys or imported keys, but the source reviewed provides no deterministic consecutive-key relation and no evidence connecting MultiBit to the puzzle.

## Source-level observations

### 1. New wallet creation

`MultiBitService` creates a new `Wallet`, constructs one `new ECKey()`, and adds it. This is consistent with a single independently generated initial key, not an HD master/child tree.

Source: https://github.com/Multibit-Legacy/multibit/blob/10b73742576cd43b50157ffcbee99af6acdff5a2/src/main/java/org/multibit/network/MultiBitService.java

### 2. Bulk receiving-address creation

`CreateNewReceivingAddressSubmitAction` reads the requested address count and loops from `0` to that count. Each iteration constructs a fresh `new ECKey()` (or encrypts that freshly constructed key), appends it to an `ArrayList`, and later adds the list to the wallet. This establishes that the UI can create many keys in one operation; it does not establish that those private scalars are consecutive or derived from a shared seed.

Source: https://github.com/Multibit-Legacy/multibit/blob/10b73742576cd43b50157ffcbee99af6acdff5a2/src/main/java/org/multibit/viewsystem/swing/action/CreateNewReceivingAddressSubmitAction.java

### 3. Export behavior

`PrivateKeysHandler.createKeyAndDates` walks `wallet.getKeychain()` and appends each key to the export collection in that iteration order. `outputKeys` writes that collection sequentially. The method does not sort keys by private scalar or derive them. The export's optional dates are based on transaction usage; keys without an individual usage date may receive the wallet's overall last-usage date.

Source: https://github.com/Multibit-Legacy/multibit/blob/10b73742576cd43b50157ffcbee99af6acdff5a2/src/main/java/org/multibit/file/PrivateKeysHandler.java

### 4. Dependency caveat

The 0.5.18 source POM pins `0.11.2-MB-ALICE`, a MultiBit-specific bitcoinj fork. The project README says this fork exists for legacy wallet serialization issues and points to an old Google Code source repository/branch. The application-level call to `new ECKey()` is clear, but this audit has not yet independently inspected and reproduced the exact fork's random-number implementation. Therefore this note does not certify the underlying RNG, Java runtime entropy, or all release-build behavior.

Dependency evidence: https://github.com/Multibit-Legacy/multibit/blob/10b73742576cd43b50157ffcbee99af6acdff5a2/pom.xml

Project README: https://github.com/Multibit-Legacy/multibit/blob/10b73742576cd43b50157ffcbee99af6acdff5a2/README.md

### 5. Release identity

The 0.5.18 release notes date the release to 28 April 2014 and say it upgraded to bitcoinj 0.11.2. The source commit reviewed is the 23 April 2014 release-preparation commit. The exact source POM identifies the forked artifact as `0.11.2-MB-ALICE`; the release notes' short version label should not be mistaken for proof that the unmodified upstream bitcoinj artifact was used.

Release notes: https://github.com/Multibit-Legacy/multibit/blob/master/release_notes_full.txt

## Relevance to Puzzle #71

- **HD child-sequence hypothesis:** strongly disfavored for MultiBit Classic by the application code reviewed; Classic creates standalone ECKey instances rather than HD children.
- **Bulk generation:** confirmed as a UI capability, but bulk generation is a batch of fresh ECKey constructions, not evidence of scalar consecutiveness.
- **Export order:** keychain iteration order is preserved by the export path, but order preservation does not turn random keys into a predictable sequence.
- **Imported keys:** the wallet also supports private-key import. A wallet export could therefore contain keys generated elsewhere; seeing MultiBit in a historical workflow would not identify the original generator.
- **RNG weakness:** unresolved at the exact `0.11.2-MB-ALICE` dependency level. No vulnerability or seed-recovery shortcut has been established.
- **Attribution:** no primary evidence links the Puzzle #71 creator, wallet file, binary, backup, or exported keys to MultiBit.

## Decision

Downgrade MultiBit Classic from a plausible deterministic-sequence lead to a low-priority historical candidate. Do not run seed guesses or GPU searches against it. Reopen only if primary evidence links the puzzle creator to a MultiBit Classic wallet/export or if the exact Alice fork yields a concrete, independently reproducible RNG defect.

MultiBit HD must remain a separate candidate: it is a different product with a different derivation architecture and must not inherit this Classic conclusion.

No private key was recovered. No candidate interval was searched. No funds were moved or transactions broadcast.