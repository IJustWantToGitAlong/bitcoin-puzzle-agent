# MultiBit HD seed-path and BIP32 compatibility boundary — 5 December 2026

## Executive finding

MultiBit HD is a historically relevant deterministic-wallet project, but the strongest directly inspected evidence for its distinctive soft-wallet key-generation path is dated **after** the Puzzle #71 funding transaction. The public issue record documents a concrete seed/entropy handling bug and the developers' correction plan in March 2015. This is not creator linkage and does not establish a pre-2015-01-15 generator match.

The project website says MultiBit HD was open-sourced on 2014-08-13 and describes active development during 2013–2014. That makes the project itself historically relevant. However, the exact Beta 7 implementation discussed in issue #445 and its distinctive compatibility defect cannot be promoted to a pre-funding candidate without an exact pre-cutoff source/tag/binary pin.

## Primary evidence

### Project chronology

The official MultiBit HD blog records:
- A sneak preview on 2014-03-17.
- The project was made open source on 2014-08-13.
- Issue #445 was opened on 2015-03-04.
- The issue's Beta 8 milestone and the reported Beta 7 behavior are in March 2015.

Source: https://multibit-hd.org/blog.html

### Exact wallet behavior documented in issue #445

GitHub issue #445, opened 2015-03-04, is titled "MultiBit HD soft wallets are incompatible with other BIP32 m/0' wallets (BIP39 mnemonic conversion is incorrect)".

The report describes the wallet's first receiving key under path m/0'/0/0, and explains that the wallet passed the 64-byte PBKDF2 BIP39 seed to a BitcoinJ DeterministicSeed constructor that expected entropy. The result was a different key tree from a normal BIP39-to-BIP32 wallet using the same mnemonic. The issue gives a reproducible public test vector; this report intentionally does not reproduce the mnemonic or derived values.

On 2015-03-05, MultiBit developer Jim confirmed the first address and path. On 2015-03-06, he added tests explicitly contrasting the old incorrect seed-as-entropy construction with the corrected entropy-based construction. On 2015-03-19, the developer summarized the bug as treating seed bytes as entropy in the BitcoinJ API.

Sources:
- https://github.com/Multibit-Legacy/multibit-hd/issues/445
- https://raw.githubusercontent.com/bitcoin-solutions/multibit-website/release-4.0.0/src/main/resources/views/html/en/blog/2015-03-10-bip32-wallet-compatibility.html

### Source-level corroboration

The current repository's WalletManager.java contains:
- A legacy method explicitly named `badlyGetOrCreateMBHDSoftWalletSummaryFromSeed`.
- A comment that the method does not produce BIP32-compliant wallets.
- A call to `new DeterministicSeed(seed, "", creationTimeInSeconds)` followed by `Wallet.fromSeed(...)`.
- A separate corrected method accepting both entropy and seed, with a comment that DeterministicSeed expects entropy.

Source:
https://github.com/Multibit-Legacy/multibit-hd/blob/develop/mbhd-core/src/main/java/org/multibit/hd/core/managers/WalletManager.java

A source snapshot at commit `88bf9ec6863ec0bc33fc1796a80736b038f004b9` (2015-03-03) contains the seed-as-entropy call. The commit is dated after the 2015-01-15 Puzzle #71 funding cutoff:
https://github.com/Multibit-Legacy/multibit-hd/commit/88bf9ec6863ec0bc33fc1796a80736b038f004b9

## Assessment for Puzzle #71

- MultiBit HD existed as a project before the cutoff: **VERIFIED**.
- The project had deterministic-wallet functionality: **VERIFIED** at the project level.
- The distinctive Beta 7 seed-as-entropy implementation is directly documented in March 2015: **VERIFIED**.
- That exact implementation is proven to have been in a released or usable build by 2015-01-15: **NOT ESTABLISHED**.
- Its unusual seed conversion could produce a deterministic sequence: **YES, as a general software capability**, but this does not make it a Puzzle #71 source.
- MultiBit HD generated Puzzle #71's source keys: **NO EVIDENCE**.
- Any link to the creator, source seed, path, mask transform, or puzzle scalars: **NONE**.

The March 2015 evidence is useful because it shows that "deterministic wallet" did not necessarily imply a standard BIP32 seed interpretation. But it is too late to establish the exact implementation as the source of a puzzle funded on 2015-01-15. Do not backdate the issue's implementation to the earlier project preview or source-publication date.

## Research disposition

Keep MultiBit HD in a **date-boundary / unresolved historical note**, not as a promoted pre-cutoff candidate. Reopen only if a dated archive, tag, release binary, or commit before 2015-01-15 pins the same soft-wallet derivation code. No seed guesses, mnemonic enumeration, key derivation against Puzzle #71, or scans are warranted.

## Safety and reproducibility boundary

No mnemonic candidates, seed candidates, private keys, puzzle scalars, or Puzzle #71 ranges were generated or tested. No pool account, token, pool connection, paid compute, AWS, or paid IBM service was used.
