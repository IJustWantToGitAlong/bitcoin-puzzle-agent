"""Project Puzzle #71 runtime at externally reported GPU rates.

These are feasibility scenarios only. No GPU is measured here and no keys are
generated or searched. Published rates are third-party claims for related
secp256k1 + HASH160 address-generation workloads, not validated Puzzle #71
throughput on this project.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

CANDIDATES = 1 << 70
SECONDS_PER_YEAR = 365.25 * 24 * 60 * 60

# Publicly reported end-to-end rates; provenance and comparability are explicit.
SCENARIOS = [
    {
        "name": "GTX 1080 Ti (third-party report)",
        "checks_per_second": 54_800_000,
        "source": "https://github.com/reusteur73/secp256-cuda",
        "source_note": "Repository README reports 54.8 M keys/s in endomorphism mode.",
    },
    {
        "name": "RTX 3090 (third-party report)",
        "checks_per_second": 2_190_000_000,
        "source": "https://github.com/FlareCO/cuda-vanity-secp256k1",
        "source_note": "Repository README reports about 2.19 Gkey/s for its optimized vanity pipeline.",
    },
]


def years(checks, rate):
    return checks / rate / SECONDS_PER_YEAR


def build_report():
    rows = []
    for scenario in SCENARIOS:
        rate = scenario["checks_per_second"]
        expected_checks = (CANDIDATES + 1) / 2
        rows.append({
            **scenario,
            "full_interval_years": years(CANDIDATES, rate),
            "expected_hit_years_uniform_assumption": years(expected_checks, rate),
        })
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "external GPU feasibility scenarios; not project measurements",
        "candidate_count": str(CANDIDATES),
        "expected_checks_under_uniform_key_assumption": f"{CANDIDATES // 2}.5",
        "expected_checks_formula": "(N+1)/2",
        "assumption": "Reported address-generation rate is treated as if it were sustained Puzzle #71 candidate HASH160 checks per second. This is an optimistic comparability assumption, not a validated equivalence.",
        "scenarios": rows,
        "conclusion": "Even the cited RTX 3090 claim implies millennia for the 2^70 interval. A local GPU benchmark may refine the estimate but does not make this interval practically searchable with one consumer GPU.",
        "limitations": [
            "Third-party performance claims are self-reported and not independently reproduced by this repository.",
            "Workloads, key-generation algorithms, batching, GLV use, and counting conventions may differ.",
            "Thermal throttling, power limits, driver versions, and sustained performance are not modeled.",
            "No GPU hardware is accessed; no candidate scalars, private keys, or Puzzle #71 search are generated.",
        ],
    }


def main():
    report = build_report()
    output = Path("reports/puzzle71_gpu_feasibility.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
