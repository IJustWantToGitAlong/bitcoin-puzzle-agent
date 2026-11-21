# Bitcoin Puzzle #71: reproducible feasibility note

Generated (UTC): 2026-11-21T04:58:05.873604+00:00
- Address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU` (Base58Check valid mainnet P2PKH)
- HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`
- Inclusive interval: `0x400000000000000000` to `0x7fffffffffffffffff`
- Exact candidate count: `1180591620717411303424 = 2^70`
- Expected candidate checks under uniformity: `590295810358705651712.5` (exact; approximately `2^69`),
- Nominal catalog reward: 7.1 BTC (not a live-balance assertion)

## Which algorithms fit?

**Address-only classical search:** derive each candidate public key, compress it, compute HASH160, and compare. The expected work is about half the interval if the hidden key is uniformly distributed.

**Kangaroo / BSGS:** not directly usable from HASH160 alone. They solve a bounded discrete logarithm when the public curve point is known. A P2PKH spend can reveal the public key, but no such point is supplied by this puzzle's address-only record.

**Quantum:** Grover offers a theoretical quadratic query reduction for generic preimage search, but the reversible secp256k1 and HASH160 oracle is enormous. Shor applies to the discrete-log problem if a public key is available, but needs a large fault-tolerant quantum computer. The project's two-qubit IBM experiments do not make either route practical.

## Research discipline

- This is a public-metadata and feasibility report, not a claim that a key has been found.
- No private keys are generated or searched; no wallet is accessed; no transaction is signed.
- The catalog's nominal prize is not assumed to be the live spendable balance.
