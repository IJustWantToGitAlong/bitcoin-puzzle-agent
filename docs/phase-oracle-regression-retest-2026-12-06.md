# Phase-oracle regression retest — 2026-12-06

## Outcome

The integrated toy Eisenstein QROM and group-accumulator test now passes on the current `main` snapshot.

- Commit under test: `57c83710454ae63df827bd5266c339e57cb3ea32`
- Quantum Offline Tests run: [47597322080](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47597322080) — completed successfully.
- Bitcoin Puzzle Research run: [47597322076](https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/47597322076) — completed successfully.
- Integrated test step: all 7 tests in `test_toy_eisenstein_point_accumulator.py` passed; the step completed in 6.710 seconds.
- The report-generation command also completed and emitted the W=2 and W=3 results below.

This is a successful regression retest, **not a demonstrated root-cause fix**. The earlier December 5 runs failed at the combined deferred-phase oracle. The intervening source change only adds diagnostics; it does not alter gate operations, measurement behavior, or phase-correction logic. The earlier failure therefore remains unexplained until its exact source snapshot and measurement sequence can be compared with this passing run.

## Exhaustive toy results from the passing run

| Width | Toy field | Raw residue inputs | Canonical representatives | Basis lanes per branch | Measurement branches | Total Toffoli | Peak live qubits |
|---|---:|---:|---:|---:|---:|---:|---:|
| W=2 | F_13 | 16 | 4 | 304 | 10 | 317 | 38 |
| W=3 | F_67 | 64 | 12 | 4,672 | 10 | 846 | 54 |

The ten branches per width are forced measurement outcomes 0 and 1, plus seeded common-outcome branches for seeds 0 through 7.

For both widths, the generated report marks all of the following true:

- deferred phase oracle matches the independent truth-table reference;
- deferred phase is removed and all final phases are global;
- canonical conversion and x/y/group QROM payloads are exact;
- unit selection, controlled y-negation, identity flags, and group-index accumulation are exact;
- affine point-addition cross-checks agree;
- raw residues are restored and internal ancillas are clean.

The accumulator is still a reversible **toy group-index accumulator**. Affine elliptic-curve addition is an independent classical cross-check, not a reversible affine-coordinate point-addition circuit. These results are not a secp256k1 circuit, a physical QPU execution, or a Puzzle #71 search.

## Diagnostic instrumentation

Commit `57c83710454ae63df827bd5266c339e57cb3ea32` adds two failure-only diagnostic fields to the integrated run's cleanup report:

- `phase_oracle_alignment`: mismatch count and representative lane sample;
- `phase_oracle_mismatch_examples`: lane index, original residue, accumulator input, canonical representative, sign, unit, expected phase, and actual phase.

The diagnostics are emitted when a run reports its cleanup data. They are intended to turn a future regression into a concrete lane-level counterexample. They do not change the circuit or weaken any assertion.

## What remains open

1. The cause of the December 5 failures is not yet known. Do not describe the regression as fixed solely because the current run passes.
2. If it recurs, compare the failing run's exact source revision and deterministic measurement record against the current passing revision before changing the oracle.
3. The next algorithmic milestone remains a reversible affine point-addition core, including identity, doubling, inverse-point, and zero-y cases. The current scalar-coordinate accumulator does not satisfy that milestone.

## Puzzle #71 status boundary

The same research workflow refreshed the public address monitor. Its 2026-12-06 02:16 UTC snapshot reported 7.10198116 BTC confirmed at the target P2PKH address, 75 historical funding transactions, and no confirmed or pending spend. This is a third-party explorer snapshot; it does not prove that the public key is unavailable from every possible external source. The monitor performed no private-key search and constructed or signed no transaction.

No paid QPU job, AWS job, BOINC account, pool work, or Puzzle #71 candidate scan was started.
