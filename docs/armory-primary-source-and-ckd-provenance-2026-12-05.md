# Armory primary-source archaeology: indexed ChildKeyDeriv and classic chaining — 2026-12-05

## Executive result

The 2012 indexed Armory derivation vector has now been independently reconstructed against the original author's published outputs. A standard-library-only implementation reproduces **all 13 private scalars and chain codes** in Alan Reiner's gist, and an independent public-only walk reproduces all 13 corresponding public points.

The formula is therefore verified against the primary vector output, even though the historical C++ implementation file itself has not yet been recovered. Alan's March 1, 2013 BitcoinTalk post directly links his C++/Crypto++ ChildKeyDeriv function in the then-existing newwallet branch and describes it as his BIP32 implementation. That historical branch is no longer listed in the upstream repository and the link now returns 404.

No Armory-to-Puzzle #71 creator linkage was found. No seed or candidate scan was run.

## Primary gist: exact observable evidence

- Author account: Alan Reiner (etotheipi).
- Gist: https://gist.github.com/etotheipi/2513316
- File: ckd_output.txt, titled “Child Key Derivation Test Vector(s)”.
- Gist creation timestamp: **2012-04-27 21:19 UTC**.
- Root test input: private scalar aa repeated 32 bytes; 65-byte uncompressed public point beginning 04 6a04ab98...; chain code dd repeated 32 bytes.
- The gist calls HDWalletCrypto().ChildKeyDeriv over 13 paths and publishes private scalars, compressed public keys, chain codes, and 13 private/public equality checks.
- Paths include M/0, M/1, external/internal branches M/0/0 and M/0/1, six address children, and M/1/1/4095 plus M/1/1/4294967295.
- The gist explicitly displays BE32 indices: 5 -> 00000005 and 4095 -> 00000fff.

The original vector output is directly inspectable at https://gist.github.com/etotheipi/2513316.

## Historical source pointer from Alan Reiner

On March 1, 2013, Alan Reiner posted in the BitcoinTalk discussion “BIP32 (Hierarchical Deterministic Wallets) code available in Java” that his C++ implementation using Crypto++ was linked as the ChildKeyDeriv function. The post identifies it as the core of his BIP32 implementation and points to:

https://github.com/etotheipi/BitcoinArmory/blob/newwallet/cppForSwig/EncryptionUtils.cpp

Discussion: https://bitcointalk.org/index.php?topic=147452.0

The newwallet branch is no longer present in the currently accessible upstream branch list. The historical post is primary provenance for the link and author attribution, but it is not a substitute for reading the deleted C++ source. The exact historical file remains a retrieval target.

## Independently verified indexed formula

For parent point P, parent scalar k, 32-byte chain code c, and uint32 child index i:

1. Serialize the parent point as the 65-byte uncompressed SEC public key: 04 || X32 || Y32.
2. Compute I = HMAC-SHA512(key=c, message=uncompressed_parent_pubkey || BE32(i)).
3. Split I into 32-byte halves IL and IR.
4. Child private scalar: k_child = IL * k mod secp256k1_order.
5. Child public point: P_child = IL * P.
6. Child chain code: c_child = IR.

This is not standard BIP32's additive child-scalar rule. The HMAC message also uses the uncompressed 65-byte parent key in these vectors.

The new reference implementation and tests are:

- scripts/armory_ckd_reference.py
- tests/test_armory_ckd_reference.py
- docs/armory-indexed-ckd-vector-reconstruction-2026-12-05.md

The tests assert exact private scalar and chain-code equality for all 13 published paths and private/public derivation equality for all 13. The first child M/0 matches private scalar c677f7e86462f30d... and chain code 38f8418a58c4519c....

## Separate older upstream Armory routine — not the indexed gist CKD

Official repository: https://github.com/etotheipi/BitcoinArmory

- Upstream commit: 4ec1fd831613d3757ffb0132564628a0f2993e47
- Commit date: 2012-04-04 04:28:50 UTC
- File: cppForSwig/EncryptionUtils.cpp
- Blob SHA-1: d1ac59de10e7ab5bdf766d2b7ace82465e0f9c40
- Header blob SHA-1: a361eb2c4110943b274ed500656b57e25a94cf4c
- Pinned source URL: https://github.com/etotheipi/BitcoinArmory/blob/4ec1fd831613d3757ffb0132564628a0f2993e47/cppForSwig/EncryptionUtils.cpp

That source exposes CryptoECDSA::ComputeChainedPrivateKey and ComputeChainedPublicKey. They derive a multiplier from chain code XOR the HASH256 of the parent public key, then multiply the parent scalar or point. These routines take no child index and are not the same API as the gist's HDWalletCrypto().ChildKeyDeriv(extended_key, index).

Do not conflate the two deterministic schemes.

## Puzzle #71 impact

This establishes that Armory had a deterministic, indexed, public/private-consistent child-key tree by April 2012, and that its published vector is reproducible. It does **not** establish that the Puzzle #71 creator used Armory, identify a root scalar or chain code for the puzzle, reveal the creator's mask, or narrow the Puzzle #71 interval.

No candidate scan was run. No key was found. No paid compute, cloud job, or QPU job was used.
