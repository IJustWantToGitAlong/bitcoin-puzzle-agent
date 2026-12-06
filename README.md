# bitcoin-puzzle-agent

Automated Bitcoin puzzle research and progress reports, plus a separate quantum experiment track across multiple providers.

## Bitcoin Puzzle #71

- `scripts/research.py`: monitors the public puzzle catalog.
- `scripts/cpython_mt19937_reference.py` and `tests/test_cpython_mt19937_reference.py`: independent pure-Python MT19937 reference for CPython integer seeding and `getrandbits(k)` word order, checked against fixed known-answer vectors and the standard-library `random.Random` implementation. Audit/reference only; not a seed scanner or puzzle solver.
- `scripts/classical_ecdlp_frontier.py` and `reports/classical_ecdlp_frontier.json`: reproduce the exact Lean-checked asymptotic ECDLP crossover arithmetic from the 2026 fast-ecdlp research artifact; this is not practical for 256-bit secp256k1 and does not attack HASH160.
- `scripts/github_actions_audit.py` and `reports/github_actions_audit.json`: read-only snapshot of the 12 most recent Actions runs, job/step statuses, failed jobs, and artifact metadata; it never dispatches or changes workflows.
- `scripts/puzzle71_analysis.py`: validates the published address, Base58Check checksum, HASH160, and exact 2^70 interval; writes reproducible analysis reports.
- `docs/bitcoin-puzzle-71-research.md`: explains the address-only search class, why kangaroo/BSGS are not currently applicable, and realistic quantum limits.
- `scripts/grover_query_estimator.py` and `scripts/grover_toy_simulator.py`: ideal query counts and small generic state-vector simulation (not a cryptographic oracle).
- `scripts/puzzle71_grover_oracle_component_sensitivity.py` and `reports/puzzle71_grover_oracle_component_sensitivity.json`: updated literature-based point-addition and HASH160 component sensitivities, with correctness caveats.
- `docs/toy-elliptic-curve-dlp-bridge.md`: specifies a checkable F17 elliptic-curve DLP example (curve, prime-order point, multiples, and known-answer target) and distinguishes it from the existing multiplicative-group Shor demonstrations; arithmetic baseline only, not a quantum circuit or Bitcoin attack.
- `scripts/toy_elliptic_curve.py` and `tests/test_toy_elliptic_curve.py`: standard-library-only finite-field point arithmetic, scalar multiplication, point-order verification, and an exhaustive F17 known-answer DLP test; classical toy reference only.
- `scripts/toy_elliptic_curve_oracle.py` and `tests/test_toy_elliptic_curve_oracle.py`: exact reversible X/CNOT/Toffoli lookup oracle for the toy function `f(u,v)=uP+vQ`, encoded as a subgroup coordinate; all 512 basis cases and inverse uncomputation are checked. This is a classically precomputed lookup, not affine point addition or a complete Shor circuit.
- `docs/reversible-toy-elliptic-curve-oracle.md`: register encoding, verification scope, and limitations for the reversible toy EC oracle.
- `scripts/toy_elliptic_curve_affine_oracle.py` and `tests/test_toy_elliptic_curve_affine_oracle.py`: reversible lookup oracle whose output is affine (x,y) plus an infinity flag; 384 basis cases and inverse uncomputation are checked. The table is classically precomputed; this is not affine point-addition arithmetic.
- `docs/reversible-toy-elliptic-curve-affine-oracle.md`: documents the affine output encoding and the distinction between a reversible lookup and a true arithmetic circuit.
- `scripts/reversible_f17_addition.py` and `tests/test_reversible_f17_addition.py`: gate-level reversible F17 addition, subtraction, constant translations, and constant multiply-accumulate; exhaustive small-field basis checks.
- `scripts/reversible_f17_multiplication.py` and `tests/test_reversible_f17_multiplication.py`: gate-level variable multiply-accumulate `z <- z + a*b mod 17`, built from binary-weighted controlled adders with X/CCX decomposition; 289 product pairs, clean ancillas, and inverse checks.
- `scripts/reversible_f17_modular_inverse.py` and `tests/test_reversible_f17_modular_inverse.py`: Fermat-exponentiation-based reversible F17 inverse translation using six variable multiply-accumulate blocks, modular addition, and full uncomputation; all 289 input pairs and inverse restoration passed Quantum Offline Tests run 221. The 49-qubit prototype uses 3,842,540 X/CX/CCX gates. See `docs/reversible-f17-modular-inverse-2026-12-06.md`.
- `docs/reversible-f17-variable-multiplication.md`: register map, gate counts, CI verification, and explicit limits of the F17 multiplication prototype.
- `scripts/odd_signed_window_recode.py`, `tests/test_odd_signed_window_recode.py`, and `reports/odd_signed_window_recode.json`: exhaustively verify centered signed-half-table and odd-only recoding bijections/fixed-offset identities on all 65,536 16-bit windows using a toy cyclic group; no EC circuit or key search.
- The scheduled workflow runs the metadata verifier and its unit tests. It does not generate or search private keys or sign transactions.

## External Bitcoin Puzzle #71 research audit

- `docs/third-party-research-audit-tanakotoshiro-2026-12-05.md`: review of a newly updated archive's mask-transform, PRNG, signature, key-position and historical transaction findings. It records which results could affect a #71 strategy and which remain conditional or non-predictive.
- `docs/multibit-classic-0518-source-audit-2026-12-05.md`: source-level audit of the April 2014 MultiBit Classic release-preparation snapshot. Bulk key creation is confirmed, but each entry is a fresh `ECKey()` rather than an HD child; exact RNG behavior in its custom bitcoinj fork remains unverified.
- `docs/multibit-hd-bip39-seed-path-boundary-2026-12-05.md`: dates MultiBit HD's distinctive seed-as-entropy / non-BIP32 soft-wallet behavior to March 2015 issue and source evidence; the exact implementation is after the Puzzle #71 funding cutoff and is not promoted as a pre-cutoff candidate.
- `docs/creator-mask-interpretation-2026-12-05.md`: separates the creator's documented N-bit difficulty prefix from the still-unknown byte-level transform from deterministic source key to puzzle scalar; records one plausible truncation/forced-bit model as an unverified hypothesis only.
- `docs/casascius-bau-upstream-source-provenance-2026-12-05.md`: pins upstream Casascius BAU source blobs and 2011–2013 commit chronology for C1/C2, UTF-8/SHA256 behavior, and uncompressed default serialization; establishes historical capability, not creator linkage.
- `docs/electrum-1-9-8-legacy-source-provenance-2026-12-05.md`: pins the official pre-2015 Electrum 1.9.8 source archive by SHA-256 and documents its legacy OldAccount stretch/sequence formula, zero-based receive/change indices, and uncompressed serialization; historical capability only, not Puzzle #71 linkage.\n- `docs/electrum-1-9-8-legacy-derivation-serialization-boundary-2026-12-05.md`: independently checks the legacy Electrum scalar formula, branch/index semantics, and uncompressed SEC1 output; explains why a separate range-transform/compression step would be required to match a compressed Puzzle #71 address. No creator linkage or seed search.
- `scripts/armory_ckd_reference.py` and `tests/test_armory_ckd_reference.py`: standard-library-only reconstruction of Alan Reiner’s experimental 2012 indexed Armory ChildKeyDeriv branch; exact private scalar and chain-code matches for all 13 published gist paths plus public-only/private-derived point equality. Not the legacy production wallet algorithm and not a Puzzle #71 scan. See `docs/armory-indexed-ckd-vector-reconstruction-2026-12-05.md`.
- `docs/armory-primary-source-and-ckd-provenance-2026-12-05.md`: directly inspects Alan Reiner's 2012 CKD vector gist and separates its indexed `HDWalletCrypto().ChildKeyDeriv` outputs from a distinct upstream 2012 `CryptoECDSA::ComputeChained*` routine; exact gist implementation source and Puzzle #71 linkage remain unverified.
- `scripts/armory_legacy_chain_reference.py` and `tests/test_armory_legacy_chain_reference.py`: source-based, standard-library-only reference for legacy Armory's sequential previous-key chain and wallet 1.35a root chain-code derivation; includes a synthetic fixed known-answer sequence and private/public-only equality tests.
- `docs/armory-production-chain-provenance-2026-12-05.md`: distinguishes experimental indexed ChildKeyDeriv from released legacy Armory wallets. Primary developer statements and source show the production wallet used sequential previous-key chaining with ChainCode XOR HASH256(PubKey), and from wallet 1.35a a deterministic HMAC-SHA256 chain code derived from the root key. No Puzzle #71 creator linkage.
- `docs/third-party-prng-recovery-code-audit-2026-12-05.md`: static audit of two independent-looking PRNG hunt repositories. Finds mismatches with CPython integer seeding and `getrandbits(256)` word order, a broken 70-bit Java output assembly, an unimplemented non-hardened BIP44 path, and missing exact Casascius C2/Electrum formulas. These defects downgrade reported negative results; they do not identify a creator seed or justify a scan.
- `docs/independent-rust-seed-engine-audit-2026-12-05.md`: source audit of an independent Rust seed-search engine. It tests generic PRNG/hash-stream models with solved-key low-bit filters, but does not implement the exact Casascius, Electrum 1.x, or Armory derivations; planted-seed recovery is synthetic validation, not evidence of the creator's seed. No runtime scan was independently run.
- `docs/multibit-alice-bitcoinj-rng-audit-2026-12-05.md`: recovered a vendored source copy of the MultiBit `0.11.2-MB-ALICE` bitcoinj fork; its `ECKey` uses default Java `SecureRandom` with Bouncy Castle key generation. This downgrades the obvious weak-RNG hypothesis, while exact original-branch provenance and platform/runtime entropy remain unproven.
- `docs/hive-mac-bitcoinkit-source-audit-2026-12-05.md`: audit of Hive Mac and its pinned BitcoinKit submodule. The inspected manager creates one standalone key and exports only the first key; this disfavors Hive Mac as a many-key source.
- `docs/hive-web-2014-bip32-bip39-provenance-2026-12-05.md`: separate audit of Hive Web (not Hive Mac); its first-party wiki dated 2014-07-16 documents BIP32 receive/change paths `m/0'/0` and `m/0'/1`, BIP39 12-word seeds, and 128-bit entropy. Pre-cutoff capability is verified; creator linkage and exact deployed source commit remain unknown.
- `docs/hive-web-exact-source-pin-2015-01-03-2026-12-05.md`: pins Hive Web source (2015-01-03), its nested `hive-wallet` package (`cb-wallet ^0.7.1`), cb-wallet v0.7.1, and exact upstream `bip32-utils@0.0.1` source. The declared cb-wallet dependency calls `.discovery`, but the exact 0.0.1 package exports a direct function, creating a source-level API mismatch. The app build generates a Browserify bundle, but no Jan 2015 production bundle/lockfile was found; production dependency resolution is unresolved. Later July/August 2015 updates move the integration to the newer API. Hive's BIP39/BIP32 design is documented, but a working pre-cutoff deployment and any Puzzle #71 creator link remain unproven.
- Follow-on audit in `docs/hive-web-exact-source-pin-2015-01-03-2026-12-05.md` verifies BitcoinJS 1.2.0's pre-cutoff BIP32 CKD and compressed-key HASH160 serialization; exact deployed `bitcoinjs-lib` version and `bip32-utils@0.0.1` tarball remain unpinned.
- Further follow-on pins BIP39 v2.0.0 source (2014-09-24): PBKDF2-SHA512, 2,048 rounds, 64-byte seed, omitted password = empty passphrase; Hive's call site and 128-bit entropy flow match. Exact deployed 2.x tarball remains unpinned.
- Build-boundary audit also pins Hive root `package.json`, Browserify build recipe, and version-bump chronology; no generated bundle or lock/shrinkwrap exists in the pinned tree, so deployed resolved dependencies remain unproven.
- Creator-statement provenance note: BitcoinTalk account `saatoshi_rising` made the consecutive deterministic-wallet/leading-mask claim in 2017; later fund movement is circumstantial corroboration, not a cryptographic identity or wallet-software link. No Hive/Wei Lu connection found.

- `docs/puzzle71-chain-rule-crosscheck-2026-12-05.md`: cross-check of the 2017 creator-claim post against the 2015/2017/2023 transaction rules; it corroborates the announced redistribution and tenfold density changes but does not identify the wallet, seed, mask, or creator identity.

- `docs/external-research-audit-2026-12-05.md`: review of recent DLP/quantum papers, AI research efforts, historical deterministic-wallet hypotheses, GPU repositories and live pool evidence. It separates address-only search from public-key ECDLP and sets the next research priorities.
- `docs/independent-historical-research-crosscheck-2026-12-05.md`: cross-checks a separate Puzzle #71 historical dossier and bounded libbitcoin/Electrum-v1 provenance. Follow-on correction: Electrum 1.9.x is a viable candidate but not uniquely implied by the 2015 funding date or creator wording; Hive Web and libbitcoin Explorer had pre-cutoff BIP32 capability. No creator-to-wallet linkage is established.
- `docs/libbitcoin-explorer-v2-electrum-codec-provenance-2026-12-05.md`: verifies Bitcoin Explorer v2.0.0 (2014-12-14) shipped Electrum-style mnemonic encode/decode; explicitly does not establish wallet child-key derivation or a Puzzle #71 link.
- `docs/libbitcoin-explorer-dependency-trace-2026-12-05.md`: records the coordinated 2014-12-13 libbitcoin 2.7.0 / client 2.0.0 / Explorer 2.0.0 release chronology, the Explorer `libbitcoin-client >= 2.0.0` build constraint, and the remaining exact-client-source gap.
- `docs/libbitcoin-explorer-v2-hd-wallet-source-audit-2026-12-05.md`: pins exact Explorer v2.0.0 source and tests for BIP32 master-key creation, indexed private/public child derivation, hardened paths, and the separate seed entropy path. Establishes historical capability, not creator linkage or the Puzzle #71 range transform.

- `docs/puzzle71-status-and-claim-signal-audit-2026-12-05.md`: dated Puzzle #71 chain-status and pool-dashboard snapshot, plus triage of an unverified “key found” claim. No key or verifiable proof was found.
- `docs/btcpuzzle-info-solo-pool-review-2026-12-05.md`: review of btcpuzzle.info's solo range pool, full-reward terms, free-access/entry-fee conditions, local key-encryption options, and hardware gates. No account, token, client, or scan was started.

## IonQ simulator and research credits

- `scripts/ionq_simulator_validation.py`: fixed-backend IonQ simulator-only validation suite (Bell pair, 3-qubit GHZ, and product-state control), with actual job IDs and counts written to JSON. It has no QPU selection or paid fallback.
- `docs/ionq-simulator-and-research-credits.md`: records IonQ's independent-researcher application guidance, the completed simulator experiments and actual job IDs/counts, the proposed hardware comparison, and billing/publication safeguards.
- IonQ Developer Relations confirmed on 4 December 2026 that independent researchers may apply and will be considered under the same criteria as other applicants. Three simulator jobs completed on 5 December 2026; their IDs and counts were sent to IonQ. The application has not yet been submitted, and no IonQ hardware credits have been awarded.
- Simulator validation is exploratory circuit engineering only. It does not solve Bitcoin Puzzle #71 or demonstrate a practical cryptographic attack.

## IBM Quantum experiments

- Every physical QPU workflow uses the shared fail-closed gate in `scripts/ibm_quantum_budget.py` and the committed ledger `reports/ibm_quantum_budget.json`. A workflow must reserve budget and push that reservation to `main` before its hardware script can initialize Qiskit.
- The ledger starts **disabled** until an owner verifies the IBM dashboard and records a fresh remaining-runtime reading. Hardware stays blocked until `enabled`, `verified_at_utc`, and `verified_remaining_runtime_seconds` are updated in a reviewed commit; verification expires after 24 hours.
- The default guard reserves the full 600-second Open Plan allowance and permits one allowlisted tomography workflow per 28-day rolling window, with 5 backend jobs and 107,520 total measurement shots (5 repetitions × 21 circuits × 1,024 shots) on `ibm_kingston`. This shot cap is a workload safeguard, not a conversion to IBM runtime. Other IBM hardware workflows are rejected by the exact workflow/backend allowlist; all six share the `ibm-qpu-28-day-window` concurrency group.
- Workflow reruns are blocked to prevent duplicate QPU submissions. Reservations are fail-closed and are not automatically refunded after failed/cancelled runs. Reconcile the ledger against IBM's dashboard before enabling a new 28-day window; do not reset by calendar month.
- See `docs/ibm-quantum-budget-guard.md` for the owner setup and reconciliation procedure.
- Hardware experiments are manual only; the tomography workflow requires an explicit free-quota confirmation and defaults to 5 repetitions at 1,024 shots. It no longer has an automatic QPU schedule.
- `scripts/ibm_quantum_bell_tomography.py`: nine-basis Bell-state tomography and physical MLE; now retains raw tomography and calibration counts.
- `scripts/bell_tomography_bootstrap.py`: resamples acquisition repetitions and multinomial outcomes, recomputes readout calibration matrices per replicate, and reports bootstrap intervals for fidelity, concurrence, and negativity.
- `schemas/quantum-experiment-result.schema.json` and `scripts/quantum_result_adapter.py`: normalize IBM raw counts, metrics, device metadata, and quota/billing status into a provider-neutral result record.
- `scripts/portable_bell_qasm.py`: generate a 21-circuit OpenQASM 2.0 Bell-tomography/calibration suite that is provider-neutral and does not dispatch jobs.

## Open Quantum and portable experiments

- `scripts/openquantum_result_adapter.py`: validate downloaded Open Quantum count records and normalize them to the same schema; preserves raw provider strings and emits `counts_logical` in ascending logical-qubit order with classical-bit mapping/order metadata. No tomography metrics until a common analysis step is run.
- `docs/open-quantum-portable-experiment.md`: experiment bundle, safe account setup, and normalization instructions.
- `docs/quantum-result-schema.md`: provider-neutral experiment record and adapter.

## Research reports and provider access
- `docs/phase-oracle-debug-trace-and-compute-reality-2026-12-06.md`: detailed CI phase-oracle failure boundary, lane-to-leaf debugging invariant, corrected live BOINC/Intel GPU snapshot, and user's CPU-only full-range time illustration. No fix or BOINC work was started.
- `docs/phase-oracle-regression-retest-2026-12-06.md`: records the successful December 6 integrated phase-oracle retest, the new lane-level failure diagnostics, and why the earlier failure is still not considered explained.
- `docs/affine-point-addition-implementation-gap-2026-12-06.md`: inventories the real F17 arithmetic versus lookup-only affine oracle, sets a reversible inversion/point-addition test contract, and audits current ECDLP paper correctness boundaries.
- `scripts/toy_affine_addition_branch_audit.py` and `tests/test_toy_affine_addition_branch_audit.py`: exhaustively classify all 196 ordered pairs on the F17 toy curve, including identity, inverse, doubling, and order-two exceptional cases.
- `docs/ci-failure-and-boinc-option-triage-2026-12-05.md`: triages the December 5 integrated toy phase-oracle CI failure, records the newly public BOINC project's current GPU/prize terms, and documents email status and approval boundaries. No client or scan was started.

- `reports/ibm-quantum-hardware-usage-review.md`: CHSH backend comparison, logged QPU shots, and free-quota caution.
- `reports/ibm-quantum-bell-tomography-summary.md`: three physical tomography acquisitions and joint-bootstrap results.
- `docs/quantum-provider-access.md`: current no-cost and sponsored QPU access matrix, including access eligibility, credit limits, and explicit billing safeguards.
- `docs/btcpuzzle-v2-client-source-security-audit-2026-12-05.md`: source-level review of the v2.0.1 solo-pool client, credential handling, RSA protection, release-verification requirements, and no-cost participation gates.
- `reports/puzzle71_gpu_feasibility.json`: optimistic third-party GPU throughput scenarios (not project benchmarks).
- `reports/puzzle71_benchmark.json`: fixed public-vector CPU throughput benchmark, with exact uniform random-order expectation `(N+1)/2`; not a candidate search.

## Safety and interpretation

The quantum experiments characterize small-device quantum correlations; they do not solve the Bitcoin puzzle. The Bitcoin research workflow validates public challenge metadata only. No private keys are stored, and no transactions are constructed or signed.
