# Bitcoin Puzzle #71 research baseline

## Verified target

- Puzzle: #71
- P2PKH address: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`
- HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`
- Inclusive scalar interval: `0x400000000000000000` through `0x7fffffffffffffffff`
- Exact interval size: `2^70 = 1,180,591,620,717,411,303,424`
- Expected candidate HASH160 checks under a uniformly located key: `2^69`
- Nominal catalog reward: 7.1 BTC. This is a catalog figure, not a live UTXO or spendability guarantee.

The local verifier in `scripts/puzzle71_analysis.py` independently checks the Base58Check checksum, mainnet P2PKH version, decoded HASH160, and exact inclusive interval arithmetic. Its test is run by the scheduled research workflow.

## Algorithm selection

### Address-only search

The available target is a P2PKH address (a HASH160 commitment), not the secp256k1 public point. A candidate scalar would have to be mapped to a public key, compressed, hashed with HASH160, and compared. Under the usual uniform-key assumption, the expected number of checks before a hit is half the interval, (2^{69}).

### Why kangaroo and BSGS are not the current route

Pollard kangaroo and baby-step giant-step solve a bounded elliptic-curve discrete logarithm when the public point (P=kG) is known. An address-only HASH160 does not provide (P). A P2PKH spend reveals the public key in the spending input, but absent such a reveal, applying a discrete-log solver is a category error.

### Quantum algorithms

- Grover search offers a theoretical quadratic reduction for generic unstructured search, but its oracle must reversibly implement secp256k1 public-key derivation and HASH160. This is far beyond the project's two-qubit IBM demonstrations and requires large fault-tolerant resources.
- Shor's algorithm attacks the elliptic-curve discrete logarithm if a public key is known. It likewise requires a large fault-tolerant quantum computer, not today's small noisy devices.
- The Bell-state and CHSH experiments are quantum-hardware characterization experiments. They do not expose the puzzle key or supply a practical Bitcoin cryptanalysis advantage.

## Research plan

1. Keep the public catalog monitor and checksum/range verifier.
2. Track independently whether the address remains unsolved and whether its public key becomes visible on-chain.
3. If the public point is ever revealed, reassess bounded discrete-log methods with exact interval/window accounting.
4. Before any classical GPU experiment, benchmark a harmless test workload and calculate full-range and expected-hit time at measured throughput. Do not confuse a small window's completion with full puzzle coverage.
5. Keep any candidate work reproducible, range-partitioned, and independently verifiable. Do not store wallet secrets or sign a spend as part of research.

## External references

- [Puzzle #71 record and range](https://lotterypuzzle.org/puzzles/71/)
- [Method distinction: address HASH160 vs known public key](https://lotterypuzzle.org/method/)
- [Exact range arithmetic](https://lotterypuzzle.org/tools/range/?n=71)
- [Puzzle glossary](https://lotterypuzzle.org/glossary/)
