# Armory production wallet derivation versus experimental indexed CKD — 2026-12-05

## Executive finding

The Armory indexed ChildKeyDeriv vector reconstructed in the companion report belongs to an experimental BIP32-style implementation in the historical newwallet branch. It should **not** be treated as the derivation used by released legacy Armory wallets.

Primary statements from Armory's own developers establish a separate production algorithm:

- On July 9, 2013, founder Alan Reiner described the released Armory wallet chain as sequential: each next private/public key depends on the immediately previous key, not a parent/index path.
- On October 30, 2016, Armory developer goatpig stated that legacy Armory HD wallets predated BIP32 and that BIP32 support was being added but was not yet available in Armory at that time.
- The same 2016 discussion says the legacy chain code is derived from the root private key, and then the address chain is generated sequentially.

For any historical Armory production-wallet hypothesis, the sequential legacy algorithm is therefore the relevant one. The indexed newwallet vector remains a separate experimental branch artifact.

## Production legacy chain: primary description

Alan Reiner's July 9, 2013 forum reply links the production source in cppForSwig/EncryptionUtils.cpp and gives the rule:

- multiplier_i = ChainCode XOR HASH256(PubKey_i)
- PrivKey_(i+1) = multiplier_i * PrivKey_i mod n
- PubKey_(i+1) = multiplier_i * PubKey_i

Here multiplication on public keys is secp256k1 scalar multiplication. The next key is chained from the immediately previous key; there is no child index in this rule.

Primary discussion: https://bitcointalk.org/index.php?topic=252796.0

The July 2013 post also says the paper backup data represents two 32-byte values: the root private key and chain code. Its human-friendly encoding uses two lines, each carrying 16 data bytes plus a 2-byte check value. This is a representation of already-derived wallet material, not evidence of a public mnemonic seed that can be guessed from the puzzle address.

## Root chain-code derivation

The upstream Armory Python source contains:

DeriveChaincodeFromRootKey(root_private) =
HMAC-SHA256(
    key = HASH256(root_private),
    message = ASCII("Derive Chaincode from Root Key")
)

The PyBtcWallet creation code comments that, for wallet version 1.35a, the chain code is derived deterministically from the root key; the earlier random-chain-code line is commented out. The source then calls DeriveChaincodeFromRootKey(plainRootKey).

Pinned upstream files:
- https://github.com/etotheipi/BitcoinArmory/blob/2a6fc5355bb0c6fe26e387ccba30a5baafe8cd98/armoryengine/ArmoryUtils.py
- https://github.com/etotheipi/BitcoinArmory/blob/2a6fc5355bb0c6fe26e387ccba30a5baafe8cd98/armoryengine/PyBtcWallet.py
- https://github.com/etotheipi/BitcoinArmory/blob/2a6fc5355bb0c6fe26e387ccba30a5baafe8cd98/cppForSwig/EncryptionUtils.cpp

The C++ source implements the XOR-with-HASH256 multiplier and multiplies both the private scalar and public point by that multiplier. This agrees with the creator's 2013 description.

## Why the indexed newwallet vector is separate

Alan's March 1, 2013 post in the BIP32 discussion links a C++/Crypto++ ChildKeyDeriv implementation in the newwallet branch and calls it his BIP32 implementation. The 2012-04-27 gist supplies indexed paths and vectors. The independently reconstructed indexed rule is HMAC-SHA512(chain, uncompressed_parent_pubkey || BE32(index)), followed by multiplication of the parent scalar/point by IL.

However, the later production-wallet description explicitly says legacy Armory keys were chained sequentially and that the legacy algorithm was unlike BIP32. A 2016 Armory developer explicitly confirms BIP32 was not yet available in legacy Armory. Thus the indexed newwallet branch is not evidence that the released Armory wallet used those indexed derivation paths.

Primary references:
- Indexed experimental implementation discussion: https://bitcointalk.org/index.php?topic=147452.0
- Indexed test vector: https://gist.github.com/etotheipi/2513316
- Production sequential derivation: https://bitcointalk.org/index.php?topic=252796.0
- Legacy-versus-BIP32 clarification: https://bitcointalk.org/index.php?topic=1665781.0

## Puzzle #71 relevance and limits

This gives a concrete, historically documented generator family to compare **if** independent evidence ever links the Puzzle #71 creator to legacy Armory. The necessary inputs would include the root private key and chain code (or an authentic wallet backup/artifact), plus the creator's exact wallet version and key/address serialization.

No such creator link or root material is known. The address-only target still does not reveal the public point needed for ordinary ECDLP methods. No candidate scalar interval reduction follows from this source archaeology.

No seed scan was run. No key was found. No paid compute, cloud job, or QPU job was used.


## Reproducible reference implementation

The repository now includes scripts/armory_legacy_chain_reference.py and tests/test_armory_legacy_chain_reference.py. The implementation follows the source formula: derive the version-1.35a chain code as HMAC-SHA256(HASH256(root_private), ASCII label), then repeatedly compute multiplier = chain_code XOR HASH256(uncompressed_previous_public_key), and multiply the previous private scalar/public point by that multiplier modulo the secp256k1 group order. It includes a fixed root-scalar-1 known-answer sequence and checks private/public-only sequence agreement for three successive children. These are synthetic reference vectors, not original-wallet data or evidence about Puzzle #71.


## Range compatibility check

The ordinary Armory chain formula does not itself explain a key intentionally constrained to Puzzle #71's 71-bit interval. If a child scalar were distributed like a random secp256k1 scalar, the chance of landing in the interval [2^70, 2^71-1] is 2^70 / n, approximately 1.02e-56 (about 2^-186) per child. Therefore an Armory-origin hypothesis would still need a separately evidenced range-forcing or masking step. No such creator-linked transform has been identified.
