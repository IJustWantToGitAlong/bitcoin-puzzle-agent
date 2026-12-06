# Bitcoin Explorer v2.0.0 HD wallet source audit — 5 December 2026

## Executive finding

The exact pre-2015 Bitcoin Explorer v2.0.0 tag contains a real BIP32 hierarchical deterministic wallet command set. This corrects the earlier narrower conclusion that the inspected Explorer evidence was only an Electrum-style mnemonic codec and a standalone entropy command.

The v2.0.0 source implements:
- `hd-new`: construct a BIP32 master extended private key from caller-supplied seed bytes (minimum 128 bits).
- `hd-private`: derive a child extended private key from an extended private key and an index, with an optional hardened-index flag.
- `hd-public`: derive a child extended public key from an extended public or private key; hardened derivation requires private material.
- `hd-to-ec`, `hd-to-address`, `hd-to-public`, and `hd-to-wif`: conversion/output helpers for the derived HD key material.

The test suite explicitly labels its derivation cases as BIP32 test vectors 1 and 2. The command source calls the library's `generate_private_key(position)` / `generate_public_key(position)` APIs. Thus Explorer v2.0.0 is a verified historical BIP32 wallet-key derivation implementation, not merely a mnemonic codec.

This makes the **Libbitcoin Explorer / SX BIP32 command family a historically plausible implementation family** for a creator statement about consecutive deterministic-wallet keys. It does not identify the creator's software, seed, path, branch, or exact scalar transform. BIP32 was not unique to Libbitcoin.

## Primary source pins

All source below was fetched from the official `libbitcoin/libbitcoin-explorer` repository at tag `v2.0.0`, published 2014-12-14. Blob SHAs are recorded so the inspected content can be independently checked.

| Source | Blob SHA | What it establishes |
|---|---|---|
| [src/commands/hd-new.cpp](https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/src/commands/hd-new.cpp) | `db58ac90e6e763ecbad9e325d30fcc1502b2903a` | Constructs `hd_private_key key(seed, network == "testnet")`; requires seed length >= `minimum_seed_size`; outputs the extended private key. |
| [src/commands/hd-private.cpp](https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/src/commands/hd-private.cpp) | `3e2d581697f59dadd7531c3d7a2475fbe8ec2560` | Adds `first_hardened_key` when requested, then calls `secret.generate_private_key(position)`. |
| [src/commands/hd-public.cpp](https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/src/commands/hd-public.cpp) | `628eafddd80cc583acd4725576470616026559e3` | Derives public children from private or public HD keys; rejects hardened derivation from public-only material. |
| [src/commands/seed.cpp](https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/src/commands/seed.cpp) | `30145edaa26fa88cff629c52681660053e42d7e6` | The separate `seed` command obtains bytes through `new_seed(bit_length)`; it is an entropy convenience command. |
| [src/utility/utility.cpp](https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/src/utility/utility.cpp) | `88ff81fbf916bbb92589d0dba15f9fed560ddc14` | Implements `new_seed` and `random_fill`; also retains a helper `new_key` that constructs an HD key from seed bytes and returns its master private scalar. |
| [model/generate.xml](https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/model/generate.xml) | `d1ffd161a32eac131b2f855e25d6a6347e2719e5` | Describes `hd-new`, `hd-private`, and `hd-public` as BIP32 commands; identifies `hd-new` as formerly `hd-seed`. |
| [test/commands/hd-new.cpp](https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/test/commands/hd-new.cpp) | `d67b17bdd517d987f49007f4e21e71ac055da42d` | Reproduces BIP32 master-key test vectors 1 and 2, plus a 128-bit seed case; rejects a 64-bit seed. |
| [test/commands/hd-private.cpp](https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/test/commands/hd-private.cpp) | `4c04284fecbae347350bcd02c750204207da98e3` | Reproduces BIP32 child-derivation vectors, including successive normal and hardened path components and index 1,000,000,000. |
| [test/commands/hd-public.cpp](https://github.com/libbitcoin/libbitcoin-explorer/blob/v2.0.0/test/commands/hd-public.cpp) | `0f9151f409180ad1993e877780e206eda810cbef` | Verifies public derivation and private-to-public derivation against BIP32 vectors, including hardened-derivation rejection for public-only keys. |

## What the exact source says about seed generation

The v2.0.0 `hd-new` command does not itself invent a seed. It takes a Base16 seed argument (or reads it from standard input), checks that it is at least 128 bits, constructs the BIP32 master key, and emits the extended private key.

The separate `seed` command calls `new_seed(bit_length)`. In the pinned v2.0.0 utility source, `new_seed` allocates the requested number of bytes and calls `random_fill`; `random_fill` seeds `std::default_random_engine` from `std::random_device` and fills bytes using `engine() % std::numeric_limits<uint8_t>::max()`. The historical project warning about platform-dependent weak randomness remains relevant. This source is not proof of a uniform or cryptographically secure entropy source on every 2014 platform.

Crucially, this randomness path only supplies the root seed. The child-key sequence is then generated deterministically by BIP32 derivation from the extended key and child indices. The dated 2014-12-11 Random Numbers wiki revision says BX moved away from implicit internal randomness in ordinary commands and made `seed` the convenience exception. That policy does not negate the BIP32 child derivation commands.

## Relationship to predecessor SX

The earlier SX history independently confirms the same family existed before the BX 2.0.0 release:
- Commit [00819fb694ae1b521931443229a41724d9b24f90](https://github.com/libbitcoin/libbitcoin-explorer/commit/00819fb694ae1b521931443229a41724d9b24f90), 2014-04-17, adds `sx hd-seed`. Its implementation accepts optional explicit entropy or generates 32 bytes, constructs `hd_private_key(entropy)`, and serializes the extended private key.
- Commit [8ac6c1f5f8988dc6efcec1bfd065296710e8e32e](https://github.com/libbitcoin/libbitcoin-explorer/commit/8ac6c1f5f8988dc6efcec1bfd065296710e8e32e), 2014-06-01, integrates the HD seed command and shared random-fill helper.
- Commit [2097e5df271121b1bee255f945a2a01ed1f0242d](https://github.com/libbitcoin/libbitcoin-explorer/commit/2097e5df271121b1bee255f945a2a01ed1f0242d), 2014-07-22, adds public-key output to the HD seed command.
- The SX `hd-priv` implementation at [38c4ea442f05a6e08cad2c175398e46f5e681037](https://github.com/libbitcoin/libbitcoin-explorer/blob/38c4ea442f05a6e08cad2c175398e46f5e681037/src/hd-priv.cpp) calls `generate_private_key(index)`, adding the hardened offset when requested.

This shows the HD-wallet capability was present in the predecessor codebase by spring/summer 2014, not retroactively inferred from modern Explorer.

## Puzzle #71 relevance — carefully bounded

The creator's public description says puzzle keys came from consecutive deterministic-wallet keys and were transformed into the puzzle interval. A BIP32 wallet can produce a deterministic indexed sequence, so this source family now meets the historical-capability part of that description.

However, the following are still unknown:
1. Whether the creator used Libbitcoin/SX/BX, another BIP32 wallet, or a different deterministic-wallet system.
2. The seed bytes, their source, and whether they were mnemonic-derived or supplied directly.
3. The derivation path, account, branch, starting index, and whether keys were generated sequentially at one path level.
4. Whether the puzzle scalar transform was low-bit truncation plus a forced high bit, a different mask, or something else.
5. Whether the puzzle's compressed/uncompressed public-key serialization matched this particular toolchain.

BIP32 outputs full-width child private scalars. They do not naturally fall into the 71-bit interval. A separate range-forcing transform is required to explain the puzzle interval. The creator's leading-bit mask statement is compatible with a truncation/forced-bit model, but the exact transform remains unproven. The presence of BIP32 commands alone does not establish that transform.

The command set does not provide evidence of a built-in bulk "generate every child key" operation. A caller could repeatedly invoke the indexed child derivation command or use the underlying library API, but that is a capability inference, not proof of the creator's workflow.

## Revised assessment

- Explorer v2.0.0 included BIP32 master-key creation: **VERIFIED**.
- Explorer v2.0.0 included indexed private child-key derivation: **VERIFIED**.
- Explorer v2.0.0 included public child-key derivation and hardened-path handling: **VERIFIED**.
- BIP32 vector conformance in its own tests: **VERIFIED**.
- SX predecessor had HD seed and indexed child derivation before the BX release: **VERIFIED**.
- BX `seed` entropy source was strong on every historical platform: **NOT ESTABLISHED**.
- Libbitcoin/SX/BX generated a creator-specific sequence for Puzzle #71: **NO EVIDENCE**.
- Exact Puzzle #71 range transform and seed/path: **UNKNOWN**.

**Priority change:** retain Libbitcoin/SX/BX BIP32 as a concrete historical candidate family for source/provenance research, rather than closing it as only a mnemonic/networking dependency. Do not elevate it above other BIP32 implementations without creator-specific linkage.

## Next bounded research gate

Look for creator-specific primary evidence that connects the puzzle to a BIP32 wallet or to Libbitcoin/SX/BX: an authenticated creator statement naming the software, a dated wallet backup, an xprv/xpub/chain-code artifact, a published derivation path, or an exact source transform. If none appears, keep this as a plausible historical implementation family and do not guess seeds, enumerate mnemonics, or launch key scans.

## Safety boundary

No seed or mnemonic candidates were generated or tested. No private-key candidate, scalar, Puzzle #71 range, or pool range was scanned. No pool connection, token, paid compute, AWS, or paid IBM service was used.
