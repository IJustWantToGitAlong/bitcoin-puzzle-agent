# Verified end-to-end Shor ECDLP challenge: 24 November 2026

## Why this matters

A new public challenge now provides a Lean-kernel-checked, end-to-end Shor circuit for the secp256k1 elliptic-curve discrete logarithm problem. Unlike point-addition-only benchmarks, its contract covers recovery of the scalar d for every nonzero public point Q = d·G with probability at least 99%, from the all-zero state.

This is a formal logical resource result, not a physical quantum-computer execution and not a solution to Bitcoin Puzzle #71.

## Latest validated candidate

The candidate was submitted as Yukon submission 9a1921ae-d6ff-40cb-b6fe-a002e91cc68b, validated in PR #213, merged to the public repository on 24 November 2026 at 10:34:55 UTC, and independently benchmarked by the challenge workflow.

| Metric | Previous promoted record | New validated candidate |
|---|---:|---:|
| Logical qubits | 1,620 | 1,615 |
| T-model bound | 250,649,780 | 240,353,597 |
| Q×T score | 406,052,643,600 | 388,171,059,155 |
| Derived Toffoli upper bound | 35,807,111 | 34,336,228 |
| Measurements | 544,000,000 | 544,000,000 |
| Recovery probability | at least 99% | at least 99% |

The candidate is 4.403760% below the previous promoted score. Relative to the deliberately unoptimized certified baseline (206,624 logical qubits × 8,918,039,383,771,648 T-model gates = 1,842,680,969,632,432,996,352 Q×T), its score is about 4.747 billion times smaller.

**Promotion status:** PR #213 is merged and the benchmark judge accepted the candidate, but the official ShorECDLP leaderboard still displayed 406,052,643,600 as its promoted record at the time of this snapshot. Therefore 388,171,059,155 is a validated merged candidate, not yet the official promoted leaderboard record.

## What was actually verified

- Benchmark run: [45359165242](https://github.com/Layr-Labs/shor-ecdlp-lean/actions/runs/45359165242)
- Candidate PR: [#213](https://github.com/Layr-Labs/shor-ecdlp-lean/pull/213)
- Validated commit: [c208938de6f580f8b95c3517239dc19fb31dd23b](https://github.com/Layr-Labs/shor-ecdlp-lean/commit/c208938de6f580f8b95c3517239dc19fb31dd23b)
- Score artifact: benchmark-score artifact 14911875495 in the workflow run.
- Judge output: accepted=true, qubits=1,615, score_tModel=240,353,597, derived Toffoli upper bound=34,336,228.
- Kernel replay passed for the 8 challenge modules, 1 judge module, and 12 entrant modules.
- The source gate checked 639 Lean sources.
- The proof used only propext, Classical.choice, and Quot.sound.

The candidate's architecture combines a 26-window sine-weighted phase-estimation schedule, signed-window lookup, a three-bit suffix readout, a five-pass signed 20-bit initial loader, fused SelectSwap lookup/unlookup, and proved ancilla/dialog-pool wire reuse.

## Cost model and limitations

The challenge score is logical qubits multiplied by an abstract T-model count. The model charges 7 for each CCX and 1 for each phase rotation P. It is not a synthesized physical T count.

The 34,336,228 Toffoli figure is a derived upper bound. The 4,000,000,000,000,000 non-Clifford figure in the artifact is also a derived upper bound equal to the challenge gate-slot limit; it is not an exact observed count. The candidate uses 544 million measurements, below the challenge limit of 47,471,340,504.

The formal score does not provide:
- a physical-qubit estimate under a specified error-correction code;
- magic-state factory layout or throughput;
- routed circuit depth or architecture-specific connectivity cost;
- an experimentally validated logical error rate for the full protocol;
- wall-clock runtime on a physical processor.

The result is stronger than a point-addition-only estimate because the challenge certificate covers the full Shor recovery protocol, but it remains an abstract, formally verified resource model.

## Keep the point-addition scoreboards separate

| Challenge | Scope | Qubits | Toffoli | Q×Toffoli |
|---|---|---:|---:|---:|
| ecdsa.fail Lean, 24 Nov | Controlled point addition | 1,543 | 2,015,277 | 3,109,572,411 |
| ECDSA.Fail Open Autoresearch, 20 Nov record | Windowed controlled point addition | 1,227 | 721,696 | 885,520,992 |

These are not complete Shor protocols. Their score is qubits × Toffoli, whereas the full ShorECDLP score is qubits × T-model. Do not rank or compare the numbers as if they were the same metric.

Sources:
- [ShorECDLP challenge and leaderboard](https://www.yukon.org/shorecdlp)
- [ecdsa.fail Lean point-addition challenge](https://www.yukon.org/ecdsafail-lean)
- [ECDSA.Fail Open Autoresearch resource page](https://quantum.starkware.co/research/ecdsa-resource-estimates)
- [ECDSA.Fail preprint](https://arxiv.org/abs/2609.09582)

## Relevance to Bitcoin Puzzle #71

Puzzle #71 currently publishes a P2PKH HASH160 address, not the secp256k1 public curve point. Shor's ECDLP algorithm requires the public point Q. The formal ShorECDLP circuit therefore advances the public-key ECDLP resource frontier but does not directly invert the address's HASH160 commitment.

If the public point were independently revealed, this full-Shor benchmark would become relevant to that different problem. Until then, the address-only problem still requires a reversible scalar-multiplication-plus-HASH160 oracle for Grover-style search; the complete cost of that oracle remains unestablished.

No private-key candidates were generated or searched, no transaction was built or signed, and no quantum hardware executed the external circuit.

## Reproducibility in this repository

The exact external artifact metrics and provenance are preserved in the external Shor snapshot JSON, its verifier, and its tests under reports/ and scripts/.
