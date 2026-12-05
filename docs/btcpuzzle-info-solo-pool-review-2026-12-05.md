# Free solo-pool option review for Puzzle #71 — 2026-12-05

## Executive finding

A newly reviewed candidate is btcpuzzle.info's solo range pool. Puzzle #71 is currently labeled **Active Solo** by the site. Its published rules say that in solo mode the worker that finds the key keeps the full puzzle reward; completed ranges are shared across workers to prevent duplicate scanning. This reward model is materially better aligned with an individual trying to retain the full 7.1 BTC than The Puzzle BOINC project's published 40% volunteer / 40% operator / 20% tax allocation.

This is a candidate to evaluate, not a recommendation to start scanning immediately. No account was created, no miner token was requested, no software was downloaded or run, and no range was claimed.

## Sources and current snapshot

- Puzzle list identifies #71 as **Active Solo**: https://btcpuzzle.info/puzzles
- FAQ defines solo mode: the worker that finds the key keeps the full reward; completed ranges are shared pool-wide: https://btcpuzzle.info/faq
- Terms of Use, section 3, says a solution found by a participant's worker belongs exclusively to that participant: https://btcpuzzle.info/terms-of-use
- Getting Started describes the client and local key handling: https://btcpuzzle.info/docs/getting-started
- Official client repository: https://github.com/ilkerccom/btcpuzzle-v2
- Latest inspected client commit: `d43d9fb18bd5e1e8bbaaba8d53355296fa7e55af`; its GitHub Actions CI run 47333586779 completed successfully.
- The site's dashboard snapshot during this review showed approximately 1.0678% of Puzzle #71's 33,554,432 ranges marked scanned. Dashboard figures change continuously and are not independently audited.

## Reward and coordination model

1. #71 is marked Solo, not Shared.
2. In Solo mode, a worker that finds the key retains the full reward; other pool members do not share that prize.
3. The pool shares completed range records, so another participant should not be assigned a range already marked complete.
4. The pool says the found key is computed locally and not sent to the pool. This is the site's claim and should be checked against the client source before use.
5. This is different from The Puzzle BOINC project, whose official About page allocates 40% to the operator and 40% among volunteers (with a tax allocation). That BOINC project is not aligned with the user's preference to retain the full reward.

## Cost and hardware caveats

- The btcpuzzle.info Terms of Use say basic access is free but reserve the right to enable a per-puzzle entry fee after a coverage threshold.
- Its FAQ currently says a user can continue scanning a fee-enabled puzzle for free by either completing at least 30 ranges of the default puzzle in the last 30 days or holding at least 0.20% of that puzzle's scanned-range share. These settings can change.
- The site advertises Cloud Search rentals. **Do not use Cloud Search or any rented GPU** under the user's no-paid-compute rule.
- Documentation is inconsistent: the getting-started guide says an NVIDIA GPU is the minimum to join, while the client README says the Rust client supports CPU, NVIDIA, AMD, and Intel backends. This must be resolved by a safe local benchmark before deciding whether it is usable.
- The user's prior Windows CPU benchmark showed 2 CPUs and no GPU model was recorded. With only two CPU threads, this is unlikely to be a practical high-throughput route; exact speed is unknown until hardware is identified and locally benchmarked.
- No payment, subscription, fee, wallet deposit, or cloud rental is authorized. If a fee becomes necessary, stop rather than pay.

## Key-security caveats

- The guide supports an RSA public-key option that encrypts a found key on the worker before it is displayed, saved, or sent. It recommends using this for machines the user does not fully control.
- The guide warns that saving encrypted keys to the pool account may expose enough range history for a malicious operator to infer the region and rescan it. For maximum privacy, do not enable account-side key storage without reviewing the current client implementation and threat model.
- Never provide a seed phrase, wallet private key, or wallet backup to the pool.
- Before any use, inspect the exact release, verify its signed checksum as the official guide instructs, inspect the client code, and test the complete key-encryption workflow on the site's test puzzle (#38). Do not use an online RSA key generator.
- Do not spend a found puzzle key through the public mempool; public documentation warns that revealing the public key can enable a competing sweep. A recovery and secure-claim plan should be prepared before any real result is handled.

## Recommendation

Keep btcpuzzle.info's solo pool as a **conditional candidate**, not an active project step. It matches the user's full-reward preference and offers shared range allocation, but a hardware fit and a strictly no-fee operating path have not been established. First identify the Windows computer's actual GPU model and VRAM; then inspect and benchmark the official client locally without creating an account, sharing a token, or starting a Puzzle #71 scan. If the system has no suitable GPU, do not rent one and do not spend money to participate.

## Actions explicitly not taken

- No account created.
- No miner token obtained or shared.
- No client downloaded, installed, or executed.
- No Puzzle #71 range requested or scanned.
- No paid cloud, rental, entry fee, or wallet transaction.
