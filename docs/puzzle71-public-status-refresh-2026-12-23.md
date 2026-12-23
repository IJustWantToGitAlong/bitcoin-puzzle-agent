# Puzzle #71 public-status refresh — 2026-12-23

## Scope

This note records public status information only. It does not initiate, support, or measure any private-scalar candidate scan. The engineering track remains on `puzzle71-opencl-validation-2026-12-12`; the scheduled candidate-search workflow previously observed on `agents/continuous-development` is a separate authorization issue.

## Fresh public source

On 2026-12-23, Written in Bitcoin's Puzzle #71 page reported that its own node checked the prize at block 981,278 and classified it as unclaimed. It lists the target address as `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`, the interval as `0x400000000000000000` through `0x7fffffffffffffffff`, and the puzzle's 7.1 BTC nominal reward.

Source: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71
Relevant page sections: status checked at block 981,278; prize facts; funded outputs; Puzzle #71 FAQ.

The same page lists three funding outputs and marks each unspent at its last scan. This is that publisher's node observation at the stated snapshot, not a live query performed by this repository.

## Cryptographic interpretation

The page classifies #71 as address-only and says no public key is visible on-chain in its snapshot. This is consistent with the need to distinguish an address/HASH160 target from a disclosed secp256k1 public point. Do not claim that ordinary ECDLP algorithms can be applied directly to a HASH160-only address.

The public source's “unclaimed” label does not validate any repository worker's candidate count, rate, checkpoint, or correctness.

## Authorization boundary

The last directly inspected scheduled run in this evidence series is run #35:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/50884409933

Its decoded job records showed 20 candidate-search shards plus a checkpoint job. The scheduled workflow source was observed on the separate `agents/continuous-development` branch:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/.github/workflows/puzzle71-candidate-search.yml

That workflow is real scalar enumeration and remains outside the authorized work in this task. This note does not claim that run #35 is the newest run on 2026-12-23; the current Actions listing was not available through the connected GitHub action surface. No new scan was initiated.

## Engineering state

The dedicated-branch CPU reference at `scripts/verify_secp256k1_hash160_reference.py` contains eight fixed public scalar vectors and explicit scalar-zero / out-of-range checks. The engineer and verifier profiles require independent fixed-vector validation and actual OpenCL device execution before any GPU correctness claim.

No code was changed and no tests were run for this documentation-only note. CPU reference CI, GPU device execution, distributed fixed-vector benchmarking, and candidate search remain separate evidence categories.

## Sources and limitations

- Public status snapshot: https://writteninbitcoin.com/en/puzzles/bitcoin-puzzle-transaction/71 (checked at block 981,278 on 2026-12-23).
- Protocol background: https://bitcoin.org/bip/141/
- Repository issue: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/issues/13

No current independent candidate-search performance claim is made. No private key, seed, wallet, or signing operation was accessed.
