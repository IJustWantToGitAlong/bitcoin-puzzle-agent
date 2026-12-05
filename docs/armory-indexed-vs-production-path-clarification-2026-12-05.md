# Armory indexed HD path versus production wallet path — source clarification (2026-12-05)

## New primary-source evidence

The official `etotheipi/BitcoinArmory` GitHub issue #204, opened 2014-05-05, contains a direct explanation from Armory collaborator `goatpig` of the production deterministic wallet chain:

- Root key derives the chain code and first address pair.
- Address pair N+1 is derived from pair N using multiplier `SHA256(SHA256(pubKey_N)) XOR chainCode`.
- The same multiplier is applied to the private scalar and public point.
- Chain code plus first public key can reproduce the watching-only sequence.

Primary source: https://github.com/etotheipi/BitcoinArmory/issues/204 (comment in the May 5, 2014 discussion).

This independently confirms that the classic sequential chain is the documented production path discussed by Armory developers in 2014. It is not the same operation as the 2012 gist's indexed `HDWalletCrypto().ChildKeyDeriv(ekey, i)` vector.

## What the source tree says about the indexed API

In the pinned upstream `PyBtcWallet.py`, `getChildExtPubFromRoot(i)` constructs an `ExtendedKey` and calls `HDWalletCrypto().ChildKeyDeriv(ekey, i)`. The surrounding source comments label this code as originally created for Bitsafe integration and as a first step toward general BIP32 support.

The exact implementation is absent from the inspected public `cppForSwig` tree and SWIG interface. The published April 27, 2012 gist still provides independently reproducible test vectors, but it does not prove that this experimental indexed API was the normal released wallet-generation path.

## Correct classification

| Armory path | Evidence status |
|---|---|
| Classic sequential chain | Direct developer explanation in issue #204; implementation in `EncryptionUtils.cpp` |
| Indexed `ChildKeyDeriv` path | 2012 published test vectors; Python call-site exists; implementation provenance unresolved |
| Puzzle #71 linkage | None found |

The indexed vector is therefore a real historical Armory derivation experiment, but it should not be described as the default production Armory key sequence. Conversely, the classic sequential chain is a documented production mode, but there is no evidence that the Puzzle #71 creator used it.

## Puzzle #71 consequence

This clarification changes the historical classification, not the search space. Neither Armory path supplies a creator-linked root key, chain code, wallet backup, source index, or exact puzzle mask. No #71 candidate scan is justified. No private-key search or paid compute was run.
