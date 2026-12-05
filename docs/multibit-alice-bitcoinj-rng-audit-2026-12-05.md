# MultiBit Classic 0.5.18: recovered Alice bitcoinj source audit

Date: 5 December 2026

## Executive finding

The previously missing MultiBit-specific bitcoinj source is now recoverable as a complete source tree embedded in a public 2015 repository. The nested project identifies itself as bitcoinj `0.11.2-MB-ALICE`, matching the exact dependency version pinned by MultiBit Classic 0.5.18. The recovered `ECKey.java` does **not** show an obvious weak-PRNG construction: it initializes a static Java `SecureRandom` with the default constructor and passes that object to Bouncy Castle's `ECKeyPairGenerator` for fresh secp256k1 keypairs.

This closes the narrow source-inspection gap enough to downgrade the specific theory that MultiBit Classic's Alice fork obviously used a predictable or hand-seeded RNG. It does **not** prove every shipped installer/runtime/platform was secure, establish the exact original Google Code branch byte-for-byte, or link MultiBit to Puzzle #71.

## Source recovery and provenance

1. MultiBit Classic's README names the Google Code fork `jimburton618-bitcoinj-coinbase-tx` and branch `bcj-0.11.2-mb-alice`:
   https://github.com/Multibit-Legacy/multibit/blob/21e2e9d653d291a7dc36d21b6fc14b2a0da48985/README.md

2. The MultiBit Classic source POM pins `0.11.2-MB-ALICE`:
   https://github.com/Multibit-Legacy/multibit/blob/10b73742576cd43b50157ffcbee99af6acdff5a2/pom.xml

3. A full nested copy of the fork exists in `citp/TwoFactorBtcWallet` under `jimburton618-bitcoinj-coinbase-tx/`. Its parent repository commit `909daab94f359d3d038dec7ce2ccffe214ca117c` is dated 8 March 2015:
   https://github.com/citp/TwoFactorBtcWallet/commit/909daab94f359d3d038dec7ce2ccffe214ca117c

   **Timestamp caveat:** inspection of that commit's diff shows it changes only the outer `README.md`; it does not add or modify the nested bitcoinj source files. Therefore 8 March 2015 is the date of the inspected repository snapshot, **not** a proven introduction date for `ECKey.java`. The source file's own first-appearance commit/history has not yet been established. Do not use this outer commit date as evidence that the exact source existed before or after the 15 January 2015 Puzzle transaction.

4. The nested parent POM declares `com.google:bitcoinj-parent:0.11.2-MB-ALICE`, and its child POM declares Bouncy Castle `bcprov-jdk15on:1.51`:
   https://github.com/citp/TwoFactorBtcWallet/blob/909daab94f359d3d038dec7ce2ccffe214ca117c/jimburton618-bitcoinj-coinbase-tx/pom.xml

5. SparkBit's README independently says its bitcoinj base is MultiBit 0.5.18's `bcj-0.11.2-mb-alice` branch:
   https://github.com/coinspark/sparkbit/blob/18c45bafc7b7aa213e7a54e0afd8fb4b60a75df8/README.md

6. The KeepKey Maven repository metadata for `0.11.2-MB-ALICE` is dated 24 April 2014 and records the POM and binary JAR. It does **not** list a sources JAR for this exact version; an earlier `0.11.1-MB-ALICE` metadata record does list a sources JAR, but that is not the version MultiBit 0.5.18 pins:
   https://github.com/keepkey/mbhd-maven/blob/aa95e0a3d6ef0097aaaf006074810cca95f770c8/releases/com/google/bitcoinj/0.11.2-MB-ALICE/_remote.repositories

**Provenance limit:** the vendored source copy is a strong lineage match, but its outer GitHub commit is dated after the January 2015 Puzzle funding transaction. The SparkBit statement and 2014 Maven artifact metadata strengthen the connection to the named MultiBit fork, but this audit does not claim a cryptographic or byte-for-byte identity proof against the original Google Code branch. The exact 0.11.2 source JAR has not been located in the inspected Maven archive; recovering the original Google Code branch or another contemporaneous source snapshot remains the best final provenance check.

## RNG implementation in the recovered fork

In the recovered `core/src/main/java/com/google/bitcoin/core/ECKey.java`:

- `java.security.SecureRandom` is imported.
- A private static final `SecureRandom secureRandom` field is declared.
- The static initializer assigns `secureRandom = new SecureRandom()`.
- The no-argument `ECKey()` constructor creates a Bouncy Castle `ECKeyPairGenerator`.
- It constructs `ECKeyGenerationParameters(CURVE, secureRandom)`, initializes the generator, and calls `generateKeyPair()`.
- No explicit seed, timestamp, counter, wallet index, or application-supplied deterministic seed is passed to this key-generation path.

Recovered source:
https://github.com/citp/TwoFactorBtcWallet/blob/909daab94f359d3d038dec7ce2ccffe214ca117c/jimburton618-bitcoinj-coinbase-tx/core/src/main/java/com/google/bitcoin/core/ECKey.java

Blob SHA reported by GitHub: `b1eccc375fb2b95dd439cea22aa55f18fad1be1d`.

The nested project POM pins Bouncy Castle 1.51. The fork's ECKey code therefore delegates keypair generation to Bouncy Castle using Java's default `SecureRandom`; the application code reviewed does not replace this with `java.util.Random` or manually seed it. A repository-wide GitHub code search for `setSeed` returned no matches, but search indexing is not a formal proof that no indirect or runtime-level entropy manipulation exists.

## Cross-check against SparkBit

The SparkBit `ECKey.java` is not byte-identical to the recovered nested file (GitHub blob SHAs differ), so it must not be substituted as the exact source. It does independently retain the same broad construction pattern: a static `SecureRandom` and Bouncy Castle keypair generation. This corroborates the implementation family, not every line of the original Alice branch.

SparkBit source:
https://github.com/coinspark/sparkbit-bitcoinj/blob/a002e0fe1c33ac8999b0f795ecc2a03a2fc0b14d/core/src/main/java/com/google/bitcoin/core/ECKey.java

## Implications for Puzzle #71

- MultiBit Classic's application code still shows standalone `new ECKey()` instances, not a deterministic HD child-key sequence.
- The recovered fork source does not reveal an obvious predictable RNG, weak PRNG, fixed seed, timestamp seed, or sequential-key construction.
- This reduces the value of MultiBit Classic as a candidate source for a consecutive deterministic key sequence.
- It does not exclude a platform/JVM-specific entropy failure, a defect in a shipped binary not represented by this source copy, or imported keys generated elsewhere. None of those possibilities currently has affirmative evidence.
- There is no primary evidence linking the Puzzle creator, the 2015 funding transaction, a creator-controlled wallet backup, or any Puzzle key to MultiBit Classic.
- The 2014 source JAR still merits retrieval and hash comparison if it can be obtained from the historical Maven archive. Do not turn this remaining provenance gap into a seed-guessing campaign.

## Decision

**Downgrade MultiBit Classic's Alice-fork RNG weakness hypothesis.** The best recovered source evidence shows default `SecureRandom` passed into Bouncy Castle's EC keypair generator, with no obvious deterministic seed path. Keep the exact archived source-JAR hash check open, but do not prioritize MultiBit Classic further unless a creator-linked wallet artifact, platform-specific entropy failure, or source/binary discrepancy is found.

No Puzzle #71 private key was recovered. No candidate scalar was searched. No seed or passphrase was guessed. No funds were moved and no transaction was constructed or broadcast.
