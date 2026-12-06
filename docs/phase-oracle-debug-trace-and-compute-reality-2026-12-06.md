# December 5 follow-up: CI phase-oracle trace and compute reality check

## 1. Exact CI failure boundary

A fresh read of the full GitHub Actions job log confirms the integrated test failure is not a generic CI or dependency problem.

The failing job ran:
`python -m unittest discover -s tests -p 'test_toy_eisenstein_point_accumulator.py' -v`

At W=2, the failing checks are:
- `deferred_phase_oracle_matches_truth_table`
- `deferred_phase_removed`
- `all_final_phases_global`

The same run reports these checks as true:
- conversion map exact;
- x/y/group QROM payloads exact;
- x-selection and residual exact;
- controlled y-negation exact;
- group-unit selection and identity flag exact;
- group-index accumulation exact;
- affine-addition cross-check exact;
- inverse restores raw residues;
- all internal ancillas clean;
- no raw residual mismatches.

The phase alignment diagnostic is exact through the point immediately before the combined phase oracle:
- after measured-carry selection: matches expected mask;
- after Db X-measurement: matches expected mask;
- after group arithmetic: matches expected mask;
- after Dx X-measurement: matches expected mask;
- before combined oracle: matches expected mask.

The failing seeds then diverge only after the combined oracle. The forced-outcome tests also fail their end-to-end phase assertion, while resource-count invariance and the diagnostic-sampling test pass. This narrows the problem to the integrated phase-oracle synthesis/application or its truth-table mapping, not the arithmetic data path.

### Source-level suspect isolated, not yet proven

The accumulator combines three records for measured payloads (Db, Dx, Dy) with the earlier carry records. The per-record dot functions are `_Dot` and `_CarryDot`; the oracle is `paper_phase_oracle` in `toy_eisenstein_paper_phase_oracle.py`.

A particularly important invariant is that the paper oracle traverses the canonical `(a,b)` address and the `(sign,j0,j1)` descriptor, then applies the phase only on the intersection of the descriptor-path lane mask and one-hot low-address lane mask. The independent reference instead evaluates every lane's record list using `representative_index[(a,b)]`. The next debugging step is to compare, for every W=2 basis lane, the oracle's actual leaf descriptor and selected one-hot slot against the reference's key/sign/unit tuple. Do not change the reference parity function or the expected mask until this mapping is proven.

The diagnostic output's `mismatch_sample` now reports real lane indices beyond lane 31, so use those lanes to construct the first minimal counterexample.

No assertion was weakened and no code fix was committed.

## 2. Corrected current The Puzzle BOINC snapshot

The live official pages were refreshed on 2026-12-06 UTC:
- Homepage: project volunteers 0.021%, last 24 hours 0.00046%, externally completed and excluded from project volunteers 0.0016%, total checked 0.023%.
- Server status: 175 users with credit, 819 computers with credit, current server-reported computing 191,436.41 GFLOPS, 1,996 tasks ready, 2,179 in progress; all listed server components running.
- Windows Intel OpenCL application version 1.21 reports 338 GFLOPS average in the current Applications table (not 342; prior snapshot had a different value).
- Official About page explicitly lists Intel Iris Xe as supported.

The official rules say the project's own search application is proprietary/not open source. It is a volunteer BOINC project with shared prize terms: 20% tax reserve, 40% operator, 40% volunteer pool (with a special treatment for bitcoin payouts). Only work returned to the project's server before a solution counts for the volunteer pool. A solve outside the project is not part of its pool; the rules say an outside solver is entitled to the entire prize. Work found with the project's assigned software/ranges belongs to the project under its rules.

### User hardware comparison — CPU only

The user's previously verified best CPU benchmark for the separate btcpuzzle 2.0.1 client was 7.71 million keys/second on the i7-1185G7. Applying that rate to all (2^{70}) candidates gives approximately 4.85 million years for a complete sequential pass, or about 2.43 million years to the mean location under a uniformly random key assumption.

This is a rough hardware-rate illustration, not a forecast for The Puzzle BOINC application; its code, implementation, CPU performance and scheduling differ. FLOPS figures on the project's application page cannot be converted directly into keys/second. The Intel GPU average of 338 GFLOPS likewise does not establish this particular laptop's key-search throughput.

The homepage's 0.00046% daily volunteer progress corresponds to roughly 595 years for a full-range pass if that one-day rate stayed constant. It will vary, and the project itself warns that completion time is unknowable. This reinforces that BOINC is not a shortcut or a credible solo path to the full prize.

### Decision

Keep BOINC as an optional shared-reward contribution, not the primary strategy. No account was created, no BOINC client attached, no app downloaded, no GPU/CPU work started, and no prize terms accepted. Explicit user approval is required before any such action.

## 3. Immediate work queue

1. Build an exhaustive W=2 lane-to-leaf trace of `paper_phase_oracle`.
2. Compare actual `(a,b,sign,unit)` leaf coverage with the independent `representative_index` mapping.
3. Identify the first lane where the expected phase bit differs and determine whether it is an address canonicalization, one-hot-index, descriptor-tree, or phase parity issue.
4. Only then propose a minimal correction and add a targeted regression test.
5. Keep this toy quantum work clearly separate from claims about solving Puzzle #71; it is not secp256k1 or a candidate search.

## Official sources

- Project homepage and progress: https://thepuzzle.cloud/
- Official About page and prize terms: https://thepuzzle.cloud/about.php
- Current Windows/Linux application table: https://thepuzzle.cloud/apps.php
- Live server status: https://thepuzzle.cloud/server_status.php
- GitHub Actions failed run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47547529871
