# Electrum 1.9.8 legacy deterministic-wallet source provenance — 2026-12-05

## Executive result

Pinned a pre-funding-date Electrum 1.9.8 source release and independently confirmed its legacy deterministic-account derivation in the Debian source mirror. This establishes that an exact, historically available Electrum 1.x generator family existed before the puzzle's 2015-01-15 funding transaction. It does **not** link Electrum, any Electrum wallet, or any seed to Puzzle #71.

No candidate scan was run. No seed, master public key (MPK), index mapping, or creator mask was recovered. This evidence does not reduce the #71 candidate interval.

## Release provenance

- Official Electrum 1.9.8 release directory: https://download.electrum.org/1.9.8/
- The directory index timestamps `Electrum-1.9.8.tar.gz` at **2014-03-17 21:16 UTC** and lists the detached `.asc` signature beside it.
- Upstream source archive SHA-256, independently recorded in Debian's 2014 acceptance notice and a later package review: `8fc144a32013e4a747fea27fff981762a6b9e14cde9ffb405c4c721975d846ff` (860,858 bytes).
- Debian acceptance notice for Electrum 1.9.8-1 (May 2014) records that same upstream tarball digest: https://lists.debian.org/debian-devel-changes/2014/05/msg00363.html
- Debian's Electrum 1.9.8-4 package metadata dates the packaging update to **2015-01-13**, two days before the puzzle funding transaction; its source package retains the upstream `1.9.8.orig.tar.gz`. The 1.9.8-4 patch series does not list changes to `lib/account.py` or `lib/bitcoin.py`.
- Debian source browser: https://sources.debian.org/src/electrum/1.9.8-4/
- Historical source package index: https://ftp.sjtu.edu.cn/sites/archive.debian.org/debian/pool/main/e/electrum/

The official upstream release directory exposes a detached signature file, but this audit did not validate that signature against a trusted signing key. The SHA-256 above is a reproducible archive identifier, not a claim that the signature was checked.

## Exact legacy derivation recovered

Primary source files in the Electrum 1.9.8-4 source tree:

- `lib/account.py`: https://sources.debian.org/src/electrum/1.9.8-4/lib/account.py/
- `lib/bitcoin.py`: https://sources.debian.org/src/electrum/1.9.8-4/lib/bitcoin.py/
- `lib/version.py`: https://sources.debian.org/src/electrum/1.9.8-4/lib/version.py/

The `OldAccount` implementation in `lib/account.py` shows:

1. Master scalar stretching: save the original seed as `oldseed`; repeat `seed = SHA256(seed || oldseed)` exactly 100,000 times; interpret the final 32-byte digest as an integer.
2. Master public key: derive a secp256k1 public point from that scalar and serialize the point coordinates without a `02/03` compressed prefix (the MPK is the 64-byte X||Y payload).
3. Child sequence integer:
   `z = int(SHA256d(ASCII(decimal(n) || ":" || decimal(for_change) || ":") || MPK_bytes))`.
   The source calls `Hash(...)`; `lib/bitcoin.py` defines `Hash(x) = SHA256(SHA256(x))`.
4. Child private scalar:
   `k_child = (k_master + z) mod curve_order`.
5. Child public point:
   `Q_child = Q_master + z*G`.
6. The legacy account uses `for_change = 0` for receiving and `1` for change. `Account.create_new_address` sets `n = len(addresses)` before appending, so each branch's generated address indices begin at **0** and advance by one.
7. `OldAccount.get_pubkey` serializes child public keys as `04 || X || Y`; `get_private_key_from_stretched_exponent` sets `compressed = False`.

The source version file identifies seed version 4 as old Electrum deterministic generation and version 6 as BIP32. This report concerns the explicit legacy `OldAccount` path; it does not claim every Electrum 1.9.8 wallet used that path.

## Important interpretation

This is a deterministic sequence of wallet child keys indexed by (change-branch, address-index), **not** a sequence of consecutive integer private scalars. The per-index offset is a double-SHA256-derived integer added to the stretched master scalar modulo the secp256k1 order.

The legacy path emits uncompressed public keys and uncompressed WIF. Puzzle #71's address verification path is based on compressed public-key serialization. That serialization mismatch means an additional transformation or reserialization choice would be needed to map this stock legacy wallet path to the puzzle addresses. The creator's later phrase about masking does not specify such a transformation, and it does not establish that Electrum was used.

## Evidence assessment

| Question | Result |
|---|---|
| Did Electrum 1.9.8 exist before the puzzle funding date? | **Yes** — official release directory dates the source archive to 2014-03-17. |
| Is the source archive pinned by a digest? | **Yes** — SHA-256 above, recorded by Debian and independently matched in package-review metadata. |
| Is the legacy derivation formula recoverable from source? | **Yes** — stretch, index/branch offset, scalar addition, and uncompressed serialization are explicit. |
| Is the legacy branch necessarily the user's/default wallet mode? | **Not established here** — the release supports both legacy seed version 4 and BIP32 seed version 6. |
| Is there a published creator-linked Electrum wallet, seed, MPK, or derivation record for #71? | **No evidence found in this audit.** |
| Does this identify the mask, puzzle-index mapping, or compressed-output handling? | **No.** |
| Does this narrow the #71 scalar search interval? | **No.** |

## Reproducibility and next gate

1. Download the upstream source archive from the official release directory.
2. Verify its digest with:
   `sha256sum Electrum-1.9.8.tar.gz`
3. Compare the extracted `lib/account.py`, `lib/bitcoin.py`, and `lib/version.py` with the Debian 1.9.8-4 source-browser copies, accounting for the documented Debian patch series.
4. Do not test seed candidates. A meaningful next step requires a creator-linked wallet backup, MPK, source-index mapping, dated mask code, or contemporaneous artifact tying this generator to the funded puzzle addresses.

## Conclusion

Electrum 1.9.8 is now a source-pinned, pre-2015 historical deterministic-wallet candidate with an exact legacy derivation formula. That is stronger provenance than a modern compatibility implementation or a third-party cracker snippet, but it remains historical capability evidence only. No Puzzle #71 linkage or candidate-space reduction has been demonstrated.

No private key was found. No key search, seed guessing, paid compute, QPU job, or transaction construction was performed.
