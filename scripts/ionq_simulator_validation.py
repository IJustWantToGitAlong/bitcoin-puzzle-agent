#!/usr/bin/env python3
"""Run a small, simulator-only IonQ validation suite.

This script intentionally fixes the backend to ionq_simulator. It has no
QPU selection, paid fallback, or hardware-dispatch option.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
from datetime import datetime, timezone
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit_ionq import IonQProvider
import qiskit
import qiskit_ionq


def build_circuits() -> list[tuple[str, QuantumCircuit]]:
    bell = QuantumCircuit(2, 2, name="bell_pair")
    bell.h(0)
    bell.cx(0, 1)
    bell.measure([0, 1], [0, 1])

    ghz = QuantumCircuit(3, 3, name="ghz_3")
    ghz.h(0)
    ghz.cx(0, 1)
    ghz.cx(1, 2)
    ghz.measure([0, 1, 2], [0, 1, 2])

    control = QuantumCircuit(2, 2, name="product_state_control")
    control.x(0)
    control.measure([0, 1], [0, 1])

    return [
        ("bell_pair", bell),
        ("ghz_3", ghz),
        ("product_state_control", control),
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shots", type=int, default=512)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/ionq_simulator_validation.json"),
    )
    args = parser.parse_args()

    if args.shots < 1 or args.shots > 10000:
        parser.error("--shots must be between 1 and 10000")
    if not os.environ.get("IONQ_API_KEY"):
        parser.error("Set IONQ_API_KEY in the environment; never put it in source code")

    # The backend name is deliberately fixed. Do not replace with a QPU target.
    provider = IonQProvider()
    backend = provider.get_backend("ionq_simulator")

    report = {
        "schema_version": "1.0.0",
        "provider": "IonQ",
        "backend": "ionq_simulator",
        "execution_type": "simulator",
        "physical": False,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "shots_per_circuit": args.shots,
        "environment": {
            "python": platform.python_version(),
            "qiskit": qiskit.__version__,
            "qiskit_ionq": getattr(qiskit_ionq, "__version__", "unknown"),
        },
        "jobs": [],
        "limitations": [
            "Simulator validation only; no physical QPU was used.",
            "These small circuits do not solve or search Bitcoin Puzzle #71.",
        ],
    }

    for circuit_id, circuit in build_circuits():
        job = backend.run(circuit, shots=args.shots)
        job_id = job.job_id()
        result = job.result()
        report["jobs"].append(
            {
                "circuit_id": circuit_id,
                "job_id": job_id,
                "shots": args.shots,
                "counts": result.get_counts(),
                "status": str(job.status()),
            }
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"{circuit_id}: job_id={job_id} status={job.status()}")

    report["completed_at"] = datetime.now(timezone.utc).isoformat()
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Saved actual simulator results to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
