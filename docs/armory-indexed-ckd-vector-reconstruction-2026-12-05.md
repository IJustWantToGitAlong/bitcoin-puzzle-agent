# Armory indexed CKD vector reconstruction — 2026-12-05

## Result

A standard-library-only independent implementation reproduces **all 13** private scalars and chain codes in Alan Reiner's 2012-04-27 Armory test-vector gist. An independent public-only walk also reproduces all 13 corresponding public points. This verifies the indexed derivation formula against the original author's published outputs.

The exact historical C++ implementation source is still missing. Alan's 2013 BitcoinTalk post links his C++/Crypto++ ChildKeyDeriv function in the then-existing newwallet branch, but that branch is no longer present in the accessible upstream repository.

## Primary sources

- Original vector: https://gist.github.com/etotheipi/2513316
- Historical author/source pointer: https://bitcointalk.org/index.php?topic=147452.0
- Historical C++ link in Alan's post: https://github.com/etotheipi/BitcoinArmory/blob/newwallet/cppForSwig/EncryptionUtils.cpp

The gist is dated 2012-04-27 21:19 UTC. It provides root private scalar aa repeated 32 bytes, the matching uncompressed public point, and chain code dd repeated 32 bytes. It publishes the output tree for 13 paths and 13 private/public equality checks. Alan's March 1, 2013 forum post says the linked C++/Crypto++ ChildKeyDeriv function is the core of his BIP32 implementation.

## Reconstructed rule

For parent point P, parent scalar k, 32-byte chain code c, and uint32 index i:

1. Serialize P as the 65-byte uncompressed SEC point 04 || X32 || Y32.
2. Compute I = HMAC-SHA512(key=c, message=uncompressed_parent_pubkey || BE32(i)).
3. Split I into IL and IR.
4. Child private scalar = IL * k mod secp256k1_order.
5. Child public point = IL * P.
6. Child chain code = IR.

This rule uses multiplication, not standard BIP32's additive scalar update. It uses the uncompressed parent public key in the HMAC message.

## Reproduction

The implementation is scripts/armory_ckd_reference.py. The tests are tests/test_armory_ckd_reference.py.

They compare every published private scalar and chain code and verify that a public-only walk yields the same public point as the private derivation for each path:

- M/0
- M/1
- M/0/0
- M/0/1
- M/0/0/0
- M/0/0/1
- M/0/0/2
- M/0/1/0
- M/0/1/1
- M/0/1/2
- M/1/1
- M/1/1/4095
- M/1/1/4294967295

The first child M/0 matches the gist's private scalar c677f7e86462f30d22eaf35798206c5df65080e9b80378232896a06f24350e7e and chain code 38f8418a58c4519cbc652d41cbaf29a069b52a0e0825474a3b1b70628854c1fb.

## Distinction from older Armory chaining

The older 2012 upstream CryptoECDSA::ComputeChainedPrivateKey/PublicKey routines are a separate, index-free deterministic chain. They use chain code XOR HASH256(parent public key) as a multiplier. They are not the indexed ChildKeyDeriv implementation documented here.

## Puzzle #71 impact

This verifies an old Armory indexed deterministic-wallet algorithm, not a Puzzle #71 creator relationship. No creator-linked root, chain code, branch, index, or mask has been identified. The Puzzle #71 candidate interval is not narrowed, and no scan was run.


## Production-wallet qualification

This indexed ChildKeyDeriv vector is from an experimental historical newwallet branch, not evidence that released legacy Armory wallets used this indexed scheme. Armory's July 2013 production-wallet description and October 2016 developer clarification identify the released legacy wallet's algorithm as sequential previous-key chaining, separate from this indexed branch. See docs/armory-production-chain-provenance-2026-12-05.md. The indexed reconstruction is retained as a precisely verified historical experiment only.
