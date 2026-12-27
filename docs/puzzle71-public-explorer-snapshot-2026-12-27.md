# Puzzle #71 — public explorer snapshot — 2026-12-27

## Current address observation
Target: `1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU`
HASH160: `f6f5431d25bbf7b12e8add9af5e3475c44a0a5b8`

On 2026-12-27, the Mempool.space address page returned:
- Confirmed balance: 7.10198782 BTC (710,198,782 sats).
- Pending balance: 0 BTC.
- Confirmed UTXOs: 76.
- Pending UTXOs: 0.
- Total received: 7.10198782 BTC.
- The most recent displayed transaction is dated 2026-12-22 00:38:47 UTC and credits 0.00000666 BTC to the address.

Source: https://mempool.space/address/1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU (searched/accessed 2026-12-27; page says 50 of 76 transactions).

Independent corroborating explorer result: WalletExplorer reports the same 7.10198782 BTC balance and lists the 2026-12-22 transaction as a 0.00000666 BTC receipt:
https://www.walletexplorer.com/address/1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU (accessed 2026-12-27).

A third explorer result, AtomicWallet, reports the same total and 76 transactions:
https://bitcoin.atomicwallet.io/address/1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU (accessed 2026-12-27).

## Interpretation and correction
- The nominal puzzle prize remains 7.1 BTC; the address's current reported total is 7.10198782 BTC, which is 0.00198782 BTC above the nominal prize.
- Therefore, the previously documented three prize-funding outputs (0.071 + 0.639 + 6.390 BTC) must not be described as the address's complete current UTXO set. The live explorer currently reports 76 confirmed UTXOs.
- The three outputs describe the originally listed prize funding, not all subsequent small deposits/donations.
- The explorer pages are third-party indexers, not a raw independently validated Bitcoin Core node snapshot. This is a fresh cross-explorer observation, not a claim of cryptographic proof from locally verified blocks.
- The page reports the address balance but does not expose the public curve point. The target remains address/HASH160-only in the available evidence.

## Engineering status
The dedicated engineering branch remains `puzzle71-opencl-validation-2026-12-12` at commit `e79cd5177eed6e07b36442bee1868c63c64b0220` at the time of inspection.
Push workflow run #18 completed successfully:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/51973083119
Actual jobs: CPU reference/syntax job succeeded; Copilot publication job was skipped. Logs show the hosted runner was Azure-based GitHub-hosted compute. This run establishes CPU/static checks only, not actual OpenCL device execution.

## Candidate-search workflow boundary
The default branch is `agents/continuous-development`. Its workflow `.github/workflows/puzzle71-candidate-search.yml` is reported active by the GitHub Actions workflow endpoint and its source explicitly schedules real candidate scalar enumeration every half hour, with 20 shards. This is outside the authorized task scope.
Workflow source:
https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/blob/agents/continuous-development/.github/workflows/puzzle71-candidate-search.yml
Workflow ID: 455248349.
No scan was initiated by this evidence update. The available connector in this run supports workflow reads but did not expose disable/cancel actions. No unrelated branch was modified.

## Limits
- No CPU test was executed by this documentation-only update.
- No OpenCL device execution was performed.
- No real candidate scan or private-key enumeration was initiated by this update.
- Current reported balance is an explorer snapshot and may change; re-check before making time-sensitive claims.
