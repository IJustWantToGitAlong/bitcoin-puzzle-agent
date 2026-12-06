# Independent historical-research cross-check — 5 December 2026

## Scope

Reviewed the public research dossier at https://github.com/lutfiEmre/bitcoin-puzzle-71-research, including its pre-2015 generator census, source-sequence reassessment, solved-key transform audit, evidence candidates, and reopen gate. Also checked current public libbitcoin documentation and source references for Electrum v1 support.

This is a source-triage note, not a key search. No seed, passphrase, private key, candidate scalar, or Puzzle #71 range was searched.

## Cross-check result

The independent dossier reaches the same central boundary as this project:

- The creator-attributed 2017 wording describes consecutive deterministic-wallet keys followed by a difficulty mask, but does not identify the wallet, seed/root, index map, byte order, or exact mask operation.
- Casascius BAU C1/C2, Electrum 1.x, Armory indexed CKD, and other period tools are historical capability candidates only. The dossier's generator census explicitly leaves their Puzzle linkage empty.
- The 82 solved-key range invariant confirms the published difficulty interval, not a source generator or a recoverable relation between different puzzle keys.
- The source sequence must be kept separate from the final puzzle scalar: K[i] -> T -> P[i] -> compressed public key -> HASH160. The unknown transform T prevents treating source-wallet formulas as direct puzzle-key formulas.
- The dossier's reopen gate requires primary linkage such as a creator-linked wallet backup, MPK/xpub/chain code, exact dated mask source, authenticated technical creator message, or a pre-existing artifact tying generator and seed material to the puzzle.

These findings agree with the existing creator-mask-interpretation, external-research-audit, and wallet provenance reports. They do not create a new evidence gate.

## libbitcoin historical-source triage

Current libbitcoin documentation exposes Electrum v1 decode/encode/to-seed commands and current source contains an electrum_v1 implementation. The project history describes a repository reorganization beginning in 2014. This confirms that libbitcoin has relevant Electrum-v1 compatibility, but the current source/docs are not by themselves proof that a particular exact implementation was available in a released build by 2015-01-15.

A bounded GitHub commit-history query against the current libbitcoin-system path for electrum_v1.cpp and hd_private.cpp, ending 2015-01-15, returned no commits. Because the repository was reorganized and the older source may live under a different historical path/repository, this is not evidence that libbitcoin lacked the functionality. It means the pre-cutoff provenance remains unresolved and needs an exact historical tag/archive plus source hash before any stronger claim.

Relevant public references:
- https://libbitcoin.org/client/commands.html — current command reference documents Electrum v1 conversion commands.
- https://github.com/libbitcoin/libbitcoin-system/blob/master/src/wallet/mnemonics/electrum_v1.cpp — current Electrum v1 implementation.
- https://libbitcoin.org/about.html — project history describes the 2014 repository split.
- https://github.com/lutfiEmre/bitcoin-puzzle-71-research/blob/main/GENERATOR_CENSUS_PRE2015.md — independent historical generator census.

## Decision

No new primary evidence connects libbitcoin, Electrum, Casascius, Armory, or another named wallet to Puzzle #71. Do not start seed guessing, passphrase cascades, address-targeted scans, or GPU work based on this census.

The only defensible next historical action is to locate and hash a dated pre-2015 libbitcoin release/archive and inspect its actual Electrum-v1 and HD source paths. If that cannot be done, record the line as unresolved rather than infer from current source.

## Safety and reproducibility boundary

- No pool account or token was used.
- No pool range was requested.
- No Puzzle #71 scan was run.
- No paid service or cloud compute was used.
- No private key or seed material was collected.