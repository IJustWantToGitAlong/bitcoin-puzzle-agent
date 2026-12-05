# Puzzle #71 rule / chain cross-check — 5 December 2026

## Result

A newly surfaced independent reproducibility note cross-checks the 27 April 2017 BitcoinTalk post against the 2015, 2017 and 2023 transactions. It strengthens confidence that the poster's stated *difficulty and redistribution rules* were operationally accurate. It does **not** identify the wallet, seed, source sequence, mask implementation, or the poster's real-world identity.

Primary / reproducibility references:
- BitcoinTalk post #248 / msg18765941 (27 April 2017): https://bitcointalk.org/index.php?topic=1306983.msg18765941#msg18765941
- 2017 Wayback capture of the complete thread: https://web.archive.org/web/20171125195524/https://bitcointalk.org/index.php?topic=1306983.0;all
- Independent check and ledger: https://gist.github.com/apeirs/1cdf2c734ef17ad4c6a3e8cc1c30cbad
- Case-board evidence summary: https://findsatoshi.work/leads/lead_0mx4iovxyee7ea822080d258f

## Reproduced chain rules reported by the independent check

| Transaction | Outputs | Per-output amount | Cumulative amount per puzzle |
|---|---:|---:|---:|
| 2015 funding | 256 | 100,000 satoshis × puzzle number N | 0.001 BTC × N |
| 2017 redistribution / top-up | 109 | 900,000 satoshis × N | 0.01 BTC × N for the paid outputs |
| 2023 top-up | 85 | 9,000,000 satoshis × N | 0.1 BTC × N for the paid outputs |

The 2017 post announced moving puzzles 161–256 into unsolved ranges and increasing density tenfold. The independent ledger reports that the 2017 transaction's 109 outputs follow the 900,000-satoshi × N rule without exception; the 2023 transaction follows the next tenfold step for its 85 outputs. It reports recomputing transaction IDs from witness-stripped raw bytes and cross-checking the 2017 outputs against Blockstream.

## What this adds

1. The 2017 account's prediction about redistribution and the announced tenfold density increase matches subsequent chain activity.
2. The phrase “masked with leading 000...0001 to set difficulty” is consistent with the usual interval interpretation for puzzle N: [2^(N-1), 2^N). The published solved-key examples are reported to fit this rule.
3. The chain/rule evidence is stronger than merely repeating the forum quote: the later transaction behavior is an independent, falsifiable check of the announced mechanics.

## What this does not add

- It does not prove that the forum account controlled the original 2015 funding keys; the post is not signed by a puzzle key.
- It does not authenticate the poster's civil identity.
- It does not reveal a deterministic-wallet brand, implementation, seed, MPK/xpub, derivation path, index offset, or exact transform T.
- It does not make Casascius, Electrum, Armory, BIP32, or any other generator more likely on the available evidence.
- It does not create a justified #71 seed search or a new cryptanalytic shortcut.

## Research decision

Keep the generator/source-sequence track **closed pending primary linkage evidence**. The best next artifact remains a creator-linked wallet backup, MPK/xpub/chain code, exact dated mask source, authenticated technical message, or pre-existing file tying a generator and seed material to the puzzle. Do not expand passphrase or seed cascades based on this corroboration alone.

## Evidence grading

- 2017 post content and date: primary forum record, preserved by a 2017 Wayback capture.
- 2015/2017/2023 transaction values and output mapping: independently reproducible on-chain facts as described in the linked script/ledger; our repository has not independently rerun that script in this note.
- Link from the poster to the original funder: **not established**.
- Generator / seed / mask identity: **not established**.
