# IonQ F17 order-two predicate benchmark

## Purpose

This is the bounded elliptic-curve follow-on experiment requested by IonQ Developer Relations. It tests a real reversible arithmetic predicate from the repository's toy elliptic-curve work, rather than another Bell/GHZ smoke test.

The curve is

`E: y^2 = x^3 + x + 4 pmod {17}`.

The benchmark prepares a coherent superposition of two valid points:

- `P=(0,2)`, an ordinary finite point.
- `T=(3,0)`, the unique order-two point, for which `2T=O` (the point at infinity).

It evaluates the reversible predicate that toggles an output flag exactly when the coordinate register equals `T`. The coordinate register is then uncomputed, leaving the control qubit correlated with the output flag. In the ideal result, only measurement strings `00` and `11` should occur.

This is a small, coherent elliptic-curve exceptional-case primitive. It is not a full point-adder, not a secp256k1 circuit, not Shor's algorithm, and not a Bitcoin Puzzle #71 attack.

## Resource specification

- Logical circuit width: 29 qubits.
- Oracle: reversible order-two-point equality predicate.
- Underlying predicate: 33 logical X/CCX gates (16 X and 17 CCX), as exhaustively checked by `tests/test_reversible_f17_order_two_doubling.py`.
- State preparation and uncomputation: 6 CNOT gates and one Hadamard.
- Shots: 2,048 by default.
- Transpilation: IonQ backend target, QIS, optimization level 1.
- The script records the actual compiled two-qubit and multi-qubit operation counts. These counts must be taken from the actual SDK compilation output, not guessed from logical CCX counts.

## Simulator command

From the repository root in PowerShell:

```powershell
$env:IONQ_API_KEY = "YOUR_IONQ_API_KEY"
py -m pip install --upgrade qiskit qiskit-ionq
py scripts/ionq_f17_order_two_benchmark.py --shots 2048 --output reports/ionq_f17_order_two_benchmark.json
```

The key is read only from the current shell environment. Never commit it or put it in a report. The script is deliberately hard-coded to `ionq_simulator`; it has no QPU selector, paid fallback, or hardware dispatch option.

## Successful IonQ simulator run — 13 December 2026

A 2,048-shot run completed successfully on the fixed `ionq_simulator` backend.

- Job ID: `01a27157-9b32-7106-a30f-a0f808d8cb20`
- GitHub Actions run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/49167241903
- Result: `JobStatus.DONE`; 2,048 returned shots; no reported error.
- Counts: `00 = 1,032`, `11 = 1,016`; no other outcomes.
- Correlated fraction: `1.000` (2,048 / 2,048).
- Diagnostic Bell smoke test: 128 shots; `00 = 54`, `11 = 74`.

The logical circuit has 29 wires, of which 20 were active before compaction. Nine idle wires were removed from the pre-transpilation circuit. However, the IonQ-target transpilation output still contained 29 qubits, so the submitted width must be reported as 29—not 20. The active-wire compaction did not yet reduce the submitted width.

Actual compiled operation counts were:
- 51 `csx` operations and 40 `cx` operations (91 compiled two-qubit operations total).
- 34 `z`, 17 `x`, 17 `sdg`, one `h`, and two measurements.
- Logical oracle: 16 `X` and 17 `CCX` gates.

This is successful simulator evidence only. No physical QPU was used, and the result does not demonstrate hardware noise behavior, quantum advantage, Shor's algorithm, a complete secp256k1 point adder, or any ability to solve Bitcoin Puzzle #71.

## Repeat simulator run with explicit initial layout — 13 December 2026

A second 2,048-shot run completed successfully after specifying an explicit initial layout for the 20 active wires.

- Job ID: `01a27173-6b4b-7667-a055-989aaa78c454`
- GitHub Actions run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/49170404323
- Result: `JobStatus.DONE`; 2,048 returned shots; no reported error.
- Counts: `00 = 1,061`, `11 = 987`; no other outcomes.
- Correlated fraction: `1.000` (2,048 / 2,048).
- Diagnostic Bell smoke test: 128 shots; `00 = 64`, `11 = 64`.

The explicit initial layout did not reduce the final transpiled/submitted width: the report still records 29 submitted qubits, even though the pre-transpilation circuit was compacted to 20 active wires. Do not describe this as a 20-qubit IonQ run. The compiled operation counts remained 91 two-qubit operations (51 `csx` and 40 `cx`), with 34 `z`, 17 `x`, 17 `sdg`, one `h`, and two measurements.

This repeat reproduces the same ideal two-outcome behavior. It is still simulator-only evidence; it does not measure physical-device noise or demonstrate quantum advantage.

## Third simulator run and active-wire accounting — 13 December 2026

A third 2,048-shot run completed successfully after adding explicit report fields for the active wires in the transpiled circuit.

- Job ID: `01a27178-9acc-70c0-a016-1340e4336025`
- GitHub Actions run: https://github.com/IJustWantToGitAlong/bitcoin-puzzle-agent/actions/runs/49171060916
- Result: `JobStatus.DONE`; 2,048 returned shots; no reported error.
- Counts: `00 = 1,003`, `11 = 1,045`; no other outcomes.
- Correlated fraction: `1.000` (2,048 / 2,048).

Across all three 2,048-shot runs, the aggregate was `00 = 3,096`, `11 = 3,048`, for 6,144/6,144 expected correlated outcomes. This confirms repeatable ideal-simulator behavior for this circuit.

The corrected report distinguishes:
- 29 original logical wires;
- 20 active logical wires after compaction (9 idle logical wires removed);
- 29 qubits in the transpiled/submitted circuit;
- 20 active submitted wires and 9 idle submitted wires.

Therefore, compaction reduces the logical circuit before transpilation, but the IonQ backend transpiler pads the submitted circuit back to 29 wires. The actual submitted width remains 29. The compiled operation inventory is unchanged: 91 two-qubit operations (51 `csx`, 40 `cx`), 34 `z`, 17 `x`, 17 `sdg`, one `h`, and two measurements.

## What the hardware experiment would add

After the simulator job completes, a Research Credits application can request the same compiled circuit on one named IonQ QPU, subject to written approval and a verified zero-out-of-pocket credit allocation. The physical run would measure how well the hardware preserves the intended two-outcome correlation after the reversible predicate and uncomputation, and would expose noise, calibration dependence, and any compilation-induced behavior that ideal simulation cannot measure.

The application should include:
- the actual simulator job ID;
- the 29-qubit logical width;
- the compiled two-qubit and multi-qubit operation counts from the report;
- the 2,048-shot result distribution;
- the SDK versions and optimization level;
- a clear statement that the circuit is a toy F17 primitive and not a Bitcoin attack.

Do not submit an application with placeholder counts or a missing job ID. Do not run on physical hardware until IonQ has approved credits, specified the covered device and limits, and confirmed a zero-cost billing path. The applicant must personally review and accept the program terms.

## Interpretation

The key success criterion is that the measured output bits are correlated (only `00` and `11` in the ideal distribution). Report the raw counts and correlation fraction. A simulator result verifies circuit construction and submission, but it does not establish physical hardware performance. The later QPU comparison is the actual hardware-specific experiment.
