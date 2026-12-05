# Armory ChildKeyDeriv implementation-boundary audit — 2026-12-05

## Scope

This audit follows the unresolved historical Armory API `HDWalletCrypto().ChildKeyDeriv(ekey, i)` used in the 2012 indexed deterministic-wallet work. The question is whether the original implementation can be traced in the public upstream source, rather than inferred solely from a published test vector or a third-party reconstruction.

## Primary-source checks

Repository inspected: `etotheipi/BitcoinArmory`, pinned commit `2a6fc5355bb0c6fe26e387ccba30a5baafe8cd98`.

Files checked directly:

- `armoryengine/PyBtcWallet.py` — contains `getChildExtPubFromRoot`, which constructs an `ExtendedKey` and calls `HDWalletCrypto().ChildKeyDeriv(ekey, i)` (lines 550–554 in the pinned file).
- `cppForSwig/CppBlockUtils.i` — no occurrences of `ExtendedKey`, `HDWalletCrypto`, or `ChildKeyDeriv`.
- `cppForSwig/EncryptionUtils.h` — exposes the older `CryptoECDSA::ComputeChainedPrivateKey` and `ComputeChainedPublicKey` APIs, but no `ChildKeyDeriv` declaration.
- `cppForSwig/EncryptionUtils.cpp` — implements those `ComputeChained*` methods, but no `ChildKeyDeriv` implementation.
- The recursive Git tree at that commit contains no separately named HD-wallet implementation source file.

This is a bounded negative finding about the inspected public tree, not proof that the implementation never existed. The missing implementation may have lived in a temporary/uncommitted branch, a generated or separately distributed extension, a submodule/dependency, or another historical source snapshot.

## What remains independently reproducible

Alan Reiner's 2012-04-27 gist, `https://gist.github.com/etotheipi/2513316`, publishes private/public child-derivation test vectors. The independently reconstructed reference in this project reproduces all 13 private scalars and corresponding public points from those vectors.

The vector-compatible rule is:

`I = HMAC-SHA512(chain_code, uncompressed_parent_pubkey || BE32(index))`

`child_private = IL * parent_private mod n`

`child_public = IL * parent_public`

`child_chain_code = IR`

This is a mathematical reconstruction validated against the published vectors. It is not a source-code provenance claim for the missing C++ implementation, and it must not be conflated with Armory's separately documented older sequential chaincode mode.

## Relevance to Puzzle #71

- The indexed derivation family is historically real and reproducible as a vector-defined algorithm.
- No evidence currently links the Puzzle #71 creator, funding keys, or target address to this Armory API or wallet.
- The vector does not identify a root private key, seed, chain code, child path, or range-masking operation for Puzzle #71.
- It therefore supplies no evidence-backed reduction of the Puzzle #71 search interval and does not justify scanning candidate keys.

## Next evidence that would change this assessment

1. A dated Armory source archive, tag, branch, SWIG interface, or build artifact containing the actual `ExtendedKey` / `HDWalletCrypto::ChildKeyDeriv` implementation.
2. A reproducible source-to-binary match for a historical Armory release that contains that API.
3. A creator-linked wallet file, backup, source disclosure, or contemporaneous record connecting this exact derivation mode to the puzzle's deterministic wallet and its range-setting transform.

Until then, keep the vector-locked reference as a test fixture and label the implementation provenance unresolved. No candidate scan or paid compute was run.
