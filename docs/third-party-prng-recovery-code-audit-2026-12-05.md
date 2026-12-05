# Independent PRNG-Recovery Code Audit — 2026-12-05

## Scope

Inspected the public source in:
- https://github.com/cascooscuro/puzzle-systematic-analysis
- https://github.com/mlartab/bitcoin-puzzle-systematic-analysis

The two repositories expose the same README and the same apparent implementation lineage. This is a static source audit; I did not execute their exhaustive scans.

Files inspected:
- `scripts/seed_hunt_all.py`
- `scripts/seed_hunt_sha256.py`
- `cpp/java_crack.cpp`
- `cpp/mt_brute.cpp`
- `scripts/z3_crack.py`

Reference implementation:
- CPython `Modules/_randommodule.c`: https://github.com/python/cpython/blob/main/Modules/_randommodule.c

## Findings

### 1. The claimed Python `random.Random` 32-bit seed scan does not reproduce Python's generator setup

The C++ MT program initializes MT19937 with the single-word `init_genrand(seed)` recurrence. Modern CPython's `random.seed(int)` converts the integer to 32-bit words and calls `init_by_array`, even for a one-word 32-bit seed. These are not the same initialization procedure.

CPython source shows:
- integer seed converted into little-endian 32-bit words;
- `init_by_array(self, key, keyused)` called for integer seeds;
- `getrandbits(k)` assembles 32-bit outputs from least-significant to most-significant word on little-endian systems.

Therefore the C++ scan's claimed coverage of Python's `random.seed(s)` 32-bit seed space is not established. It scans a different MT seeding model.

### 2. The C++ MT program assembles 256-bit outputs in the wrong word order for Python `getrandbits(256)`

The C++ helper comments that the first generated 32-bit word is the highest word and stores it in `d_words[0]`. CPython's `getrandbits(256)` fills the integer from least-significant to most-significant 32-bit word on little-endian systems.

I checked a reproducible local reference:
- `random.Random(1).getrandbits(256)` = `0x1e2feb89414c343c1027c4d1c386bbc4cd613e30d8f16adf91b7584a2265b1f5`
- Combining the eight successive `getrandbits(32)` outputs as `sum(word[i] << (32*i))` gives the same integer.
- Combining those outputs in the C++ program's big-endian order gives a different integer.

Because the puzzle constraints compare low bits, this word-order mismatch is material, not cosmetic.

### 3. The Z3 MT model has the same seed-initialization mismatch

`scripts/z3_crack.py` initializes its symbolic state with the single-word MT recurrence:
`state[0] = seed`, followed by the `1812433253` recurrence.

That models MT's `init_genrand`, not CPython's `random.seed(int)` `init_by_array` path. It also concatenates outputs in big-endian order, whereas CPython's `getrandbits(256)` places the first 32-bit output in the least-significant word.

Consequently, a SAT/UNSAT result from this model does not establish whether Python's `random.Random(seed).getrandbits(256)` was or was not used.

### 4. The Java recovery script has a broken #71 output assembly

In `cpp/java_crack.cpp`, `block71` is a `uint64_t` populated by shifting in eight 32-bit words. This discards all but the lowest 64 bits. The later expression `block71 >> 64` is therefore always zero, so the purported upper six bits of the 70-bit remainder are never recovered.

The expression `1ULL << 70` also shifts a 64-bit value by more than its width, which is undefined behavior in C++.

The earlier 33/34 seed-recovery hypothesis is a separate question; this defect means its claimed #71 key-generation path is not valid as written. No valid key can be inferred from its output code.

### 5. BIP32 wordlist script does not implement the advertised BIP44 non-hardened path

`scripts/seed_hunt_all.py` lists `m/44'/0'/0'/0/{n}`, but `derive_child_for_puzzle` returns `None` immediately on any non-hardened step. The path therefore cannot be tested by this implementation. The first three listed paths are hardened-only and use puzzle number as a hardened child index; that is a narrow set of hypotheses, not a general BIP32 test.

### 6. SHA-256 passphrase script does not test the locked Casascius C2 or Electrum 1.x formulas

It tests only `SHA256(passphrase + separator + decimal(n))` for six separators. It does not implement Casascius C2's exact slash-delimited `n/pass/n/BITCOIN` construction, nor Electrum 1.x's stretched master plus additive sequence derived from `SHA256d(n:change:mpk)`.

## What this changes

The public README's statements that the projects exhausted Python's 32-bit `random` seed space, recovered or excluded Java Random, and tested BIP32/SHA256 seed families are not supported by the inspected implementations in their current form.

This does **not** show that any of those models generated the puzzle keys. It only means those negative results should not be treated as reliable eliminations until the implementations are corrected and tested against CPython/Java reference vectors.

It also does not create a justified seed candidate. No seed search should be opened on the basis of these code defects.

## Required correction tests before any re-run

1. Match CPython's `random.seed(int)` initialization using `init_by_array` for the relevant Python version.
2. Match CPython's `getrandbits(256)` word order against multiple known fixed seeds and output vectors.
3. Add a cross-language test comparing the C++ MT output byte-for-byte with Python's `random.Random(seed).getrandbits(256)`.
4. Correct the Z3 model's initialization and output assembly, then validate it against known generated sequences before interpreting SAT/UNSAT.
5. Use at least a 128/256-bit integer representation for Java #71 output assembly and remove all shifts by 64 or more on 64-bit operands.
6. Implement true non-hardened BIP32 derivation and verify official BIP32 vectors before describing BIP44 as covered.
7. Add exact Casascius C2 and Electrum 1.x vector tests before claiming those historical families have been tested.

## Puzzle relevance and status

- Target #71 remains address-only: HASH160, not a revealed public point.
- The source wallet generator and transformation `T` remain unlinked to the creator.
- These defects downgrade third-party negative PRNG claims; they do not narrow the #71 scalar interval or identify a key.
- No key found. No scan executed. No paid compute used.
