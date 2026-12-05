# Armory primary-source archaeology: 2012 CKD vector versus classic chain derivation — 2026-12-05

## Executive result

The original Armory developer gist is now directly inspected, not merely referenced by a secondary report. It is dated **2012-04-27 21:19 UTC** and publishes an extended-key private/public derivation-tree test with 13 passing private/public equality checks, zero-based child indices, external/internal branches, and large-index cases.

However, the exact upstream implementation behind the gist's `HDWalletCrypto().ChildKeyDeriv` was **not recovered** from the official Armory repository. This is an important evidence distinction: the gist proves a working API/test and its outputs, but does not show the CKD formula itself. A separate upstream Armory C++ routine called `CryptoECDSA::ComputeChainedPrivateKey/PublicKey` exists in a 2012 source commit. It uses a different, index-free chain-multiplier construction and must not be conflated with the gist's indexed `ChildKeyDeriv`.

No Armory-to-Puzzle #71 linkage was found. No seed or candidate scan was run.

## Primary gist: exact observable evidence

- Author account: Alan Reiner (`etotheipi`).
- Gist: https://gist.github.com/etotheipi/2513316
- File: `ckd_output.txt`, “Child Key Derivation Test Vector(s)”.
- Gist creation timestamp: **2012-04-27 21:19 UTC**.
- The gist says the same sequences should be generated in private-key and public-key space and should produce the same addresses.
- Root test input: private scalar `aa` repeated 32 bytes; 65-byte uncompressed public point beginning `04 6a04ab98...`; chain code `dd` repeated 32 bytes.
- Tree includes `M/0`, `M/1`, external/internal branches `M/0/0`, `M/0/1`, address children 0, 1, 2, and `M/1/1/4095`, `M/1/1/4294967295`.
- The output records 13 `___PASSED___` private/public equality checks and publishes child private scalars, compressed public keys, chain codes, and fingerprints.
- The gist explicitly displays BE32 indices: 5 → `00000005`, 4095 → `00000fff`. Its test calls `HDW_CHAIN_EXTERNAL` and `HDW_CHAIN_INTERNAL`, with external branch 0 and internal branch 1 inferred from the path/output.

The page and contents are directly inspectable here: https://gist.github.com/etotheipi/2513316

## Separate upstream Armory source recovered (not the gist CKD implementation)

Official repository: https://github.com/etotheipi/BitcoinArmory

- Upstream commit: `4ec1fd831613d3757ffb0132564628a0f2993e47`
- Commit date: **2012-04-04 04:28:50 UTC**
- File: `cppForSwig/EncryptionUtils.cpp`
- Blob SHA-1: `d1ac59de10e7ab5bdf766d2b7ace82465e0f9c40`
- Header: `cppForSwig/EncryptionUtils.h`
- Header blob SHA-1: `a361eb2c4110943b274ed500656b57e25a94cf4c`
- Pinned source URL: https://github.com/etotheipi/BitcoinArmory/blob/4ec1fd831613d3757ffb0132564628a0f2993e47/cppForSwig/EncryptionUtils.cpp

That source exposes two distinct routines:

1. `CryptoECDSA::ComputeChainedPrivateKey(parent_priv, chain_code, parent_pub)`
   - If no public key is supplied, it computes the parent public key.
   - It forms a 32-byte multiplier by XORing the supplied chain code with `binPubKey.getHash256()`.
   - It parses the multiplier and parent scalar as unsigned big-endian integers.
   - It returns `multiplier × parent_scalar mod secp256k1_order`.

2. `CryptoECDSA::ComputeChainedPublicKey(parent_pub, chain_code)`
   - It derives the same multiplier from chain code XOR public-key hash.
   - It multiplies the parent elliptic-curve point by that multiplier and serializes the resulting public key.

This is a public/private-consistent deterministic chain operation. The method takes no child index and is not the same API as the gist's `HDWalletCrypto().ChildKeyDeriv(extended_key, index)`.

## Formula discrepancy / unresolved provenance

The independent vector-lock implementation in https://github.com/lutfiEmre/bitcoin-puzzle-71-research/blob/main/ARMORY_VECTOR_LOCK.md attributes the gist outputs to:

`I = HMAC-SHA512(chain, uncompressed_pubkey || BE32(index))`,
`k_child = IL × k_parent mod n`.

That formula is plausible and its authors report a byte-for-byte self-test against the gist's private-key output. But the exact original `HDWalletCrypto::ChildKeyDeriv` implementation source has not been located in the official upstream tree inspected here. The separate 2012 `CryptoECDSA::ComputeChained*` methods do not establish that formula.

I also performed a limited formula sanity check using the gist's stated root vector and the 2012 source's chain-XOR-HASH256 multiplier: it does not reproduce the gist's published `M/0` private scalar. This is consistent with the APIs being distinct; it is not evidence that either source is defective.

Therefore:
- Do not cite the `ComputeChained*` routine as the implementation of the gist's `ChildKeyDeriv`.
- Do not state that the HMAC-SHA512 formula is proven by primary upstream implementation source yet.
- Keep the published gist vector as primary output evidence and the HMAC formula as a secondary, independently reproduced interpretation pending exact implementation provenance.

## What remains unknown

1. The exact source file/commit implementing `HDWalletCrypto::ChildKeyDeriv` for the 2012 gist.
2. Whether it was in an unmerged branch, an external C++/SWIG dependency, a transient build artifact, or another source tree.
3. Whether any version of either Armory deterministic scheme was used by the Puzzle #71 creator.
4. The creator's root private key, chain code, branch/index mapping, and masking transformation.

## Next retrieval route

- Inspect forks or historical source archives containing `HDWalletCrypto` or `ChildKeyDeriv`, but require a pinned pre-2015 source commit and exact file hash before claiming formula provenance.
- Check the Armory repository's historical build scripts/SWIG inputs and release source archives for generated or externally linked crypto modules.
- Keep the gist vector and the older `ComputeChained*` routine as separate generator hypotheses.
- Require a creator-linked root key/chain code or contemporaneous derivation artifact before any candidate derivation or scan.

## Puzzle #71 impact

**No candidate-space reduction.** The target remains address-only and the full interval remains `[2^70, 2^71-1]`. Neither the gist nor the separate Armory source identifies the creator's wallet or mask. No key was found, no scan was run, and no paid compute or QPU job was used.
