"""Fail-closed shared budget gate for IBM Quantum hardware submissions.

The ledger is intentionally not auto-reset by calendar month because IBM plan
billing cycles may not align with calendar months. An owner must verify the
IBM usage dashboard and configure the active billing-cycle window before
hardware submissions are allowed.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

DEFAULT_LEDGER = Path("reports/ibm_quantum_budget.json")


class BudgetError(RuntimeError):
    """Raised when an IBM QPU submission is not authorized by the ledger."""


def _parse_time(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise BudgetError(f"Budget policy is not configured: {field} is missing.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise BudgetError(f"Budget policy has an invalid {field}.") from exc
    if parsed.tzinfo is None:
        raise BudgetError(f"Budget policy {field} must include a UTC offset.")
    return parsed.astimezone(timezone.utc)


def _load_ledger(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise BudgetError(f"Budget ledger is missing: {path}") from exc
    except json.JSONDecodeError as exc:
        raise BudgetError(f"Budget ledger is not valid JSON: {path}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("policy"), dict):
        raise BudgetError("Budget ledger must contain a policy object.")
    if not isinstance(data.get("reservations"), list):
        raise BudgetError("Budget ledger must contain a reservations list.")
    return data


def _active_policy(data: dict[str, Any], now: datetime) -> tuple[dict[str, Any], datetime, datetime]:
    policy = data["policy"]
    if policy.get("enabled") is not True:
        raise BudgetError(
            "IBM QPU submissions are LOCKED. Verify the IBM usage dashboard and "
            "configure reports/ibm_quantum_budget.json before enabling hardware runs."
        )
    start = _parse_time(policy.get("billing_cycle_start_utc"), "billing_cycle_start_utc")
    end = _parse_time(policy.get("billing_cycle_end_utc"), "billing_cycle_end_utc")
    if not start < end or not start <= now < end:
        raise BudgetError(
            "The configured IBM billing-cycle window is missing, invalid, or not active. "
            "Do not assume calendar-month boundaries."
        )
    verified = _parse_time(policy.get("verified_at_utc"), "verified_at_utc")
    age = now - verified
    max_age = int(policy.get("verification_max_age_hours", 24))
    if age < timedelta(minutes=-5) or age > timedelta(hours=max_age):
        raise BudgetError(
            f"IBM remaining-usage verification is stale (maximum age: {max_age} hours). "
            "Recheck the IBM dashboard before enabling another hardware run."
        )
    return policy, start, end


def reserve_budget(
    path: Path,
    *,
    run_id: str,
    workflow: str,
    jobs: int,
    shots: int,
    run_attempt: int = 1,
    now: datetime | None = None,
) -> bool:
    """Reserve the full configured runtime allowance before any QPU submission.

    Returns True when a new reservation was written, False for an identical
    reservation already created by another matrix job in the same workflow run.
    """
    if not run_id or not workflow:
        raise BudgetError("GITHUB_RUN_ID and GITHUB_WORKFLOW are required.")
    if run_attempt != 1:
        raise BudgetError("Workflow reruns are blocked from submitting additional QPU jobs; reconcile the prior reservation first.")
    if jobs < 1 or shots < 1:
        raise BudgetError("Declared QPU job and shot counts must both be positive.")

    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    data = _load_ledger(path)
    policy, cycle_start, cycle_end = _active_policy(data, current)

    existing = next(
        (item for item in data["reservations"] if str(item.get("run_id")) == str(run_id)),
        None,
    )
    if existing is not None:
        expected = {
            "workflow": workflow,
            "run_attempt": run_attempt,
            "jobs": jobs,
            "shots": shots,
            "billing_cycle_start_utc": cycle_start.isoformat(),
            "billing_cycle_end_utc": cycle_end.isoformat(),
        }
        for key, value in expected.items():
            if existing.get(key) != value:
                raise BudgetError(
                    f"Run {run_id} already has a different budget reservation; refusing to reuse it."
                )
        return False

    reserve_seconds = int(policy.get("runtime_reservation_seconds", 600))
    verified_remaining = int(policy.get("verified_remaining_runtime_seconds", 0))
    monthly_runtime_cap = int(policy.get("monthly_runtime_budget_seconds", 600))
    max_jobs = int(policy.get("max_jobs_per_cycle", 1))
    max_shots = int(policy.get("max_total_shots_per_cycle", 256))
    max_jobs_per_run = int(policy.get("max_jobs_per_run", 1))
    max_shots_per_run = int(policy.get("max_total_shots_per_run", 256))

    if reserve_seconds < 1 or reserve_seconds > monthly_runtime_cap:
        raise BudgetError("Configured runtime reservation is outside the monthly runtime cap.")
    if verified_remaining < reserve_seconds:
        raise BudgetError(
            f"Insufficient verified IBM runtime remaining: {verified_remaining}s available, "
            f"{reserve_seconds}s must be reserved. No QPU job was submitted."
        )
    if jobs > max_jobs_per_run or shots > max_shots_per_run:
        raise BudgetError(
            f"Requested workload ({jobs} jobs, {shots} shots) exceeds the per-run safety cap "
            f"({max_jobs_per_run} jobs, {max_shots_per_run} shots). No QPU job was submitted."
        )

    cycle_reservations = [
        item for item in data["reservations"]
        if item.get("billing_cycle_start_utc") == cycle_start.isoformat()
        and item.get("billing_cycle_end_utc") == cycle_end.isoformat()
    ]
    jobs_reserved = sum(int(item.get("jobs", 0)) for item in cycle_reservations)
    shots_reserved = sum(int(item.get("shots", 0)) for item in cycle_reservations)
    runtime_reserved = sum(int(item.get("reserved_runtime_seconds", 0)) for item in cycle_reservations)

    if jobs_reserved + jobs > max_jobs:
        raise BudgetError(
            f"Monthly QPU job cap reached ({jobs_reserved}/{max_jobs} already reserved). "
            "No QPU job was submitted."
        )
    if shots_reserved + shots > max_shots:
        raise BudgetError(
            f"Monthly shot cap would be exceeded ({shots_reserved + shots}/{max_shots}). "
            "No QPU job was submitted."
        )
    if runtime_reserved + reserve_seconds > monthly_runtime_cap:
        raise BudgetError(
            f"Monthly runtime reservation cap would be exceeded "
            f"({runtime_reserved + reserve_seconds}/{monthly_runtime_cap} seconds). "
            "No QPU job was submitted."
        )

    reservation = {
        "run_id": str(run_id),
        "workflow": workflow,
        "run_attempt": run_attempt,
        "jobs": jobs,
        "shots": shots,
        "reserved_runtime_seconds": reserve_seconds,
        "reserved_at_utc": current.isoformat(),
        "billing_cycle_start_utc": cycle_start.isoformat(),
        "billing_cycle_end_utc": cycle_end.isoformat(),
        "status": "reserved",
        "note": "Reservation is not automatically refunded, including after failed/cancelled runs; reconcile against IBM usage dashboard.",
    }
    data["reservations"].append(reservation)
    policy["verified_remaining_runtime_seconds"] = verified_remaining - reserve_seconds
    policy["last_reservation_run_id"] = str(run_id)
    policy["last_reservation_at_utc"] = current.isoformat()

    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=path.parent, delete=False
    ) as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
        temp_name = handle.name
    os.replace(temp_name, path)

    github_env = os.environ.get("GITHUB_ENV")
    if github_env:
        with open(github_env, "a", encoding="utf-8") as handle:
            handle.write("IQP_BUDGET_RESERVED=1\n")
            handle.write(f"IQP_BUDGET_RESERVATION_RUN_ID={run_id}\n")

    print(
        f"PASS: reserved {reserve_seconds}s of IBM runtime for {jobs} job(s) "
        f"and {shots} shot(s). Remaining verified allowance: "
        f"{verified_remaining - reserve_seconds}s."
    )
    print("Reservation is committed before hardware submission; no automatic refund.")
    return True


def require_reservation(
    path: Path = DEFAULT_LEDGER,
    *,
    env: dict[str, str] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Verify a matching reservation before a hardware script initializes Qiskit."""
    values = env if env is not None else os.environ
    if values.get("GITHUB_ACTIONS") != "true":
        raise BudgetError("IBM hardware scripts must run through the guarded GitHub Actions workflow.")
    run_id = values.get("GITHUB_RUN_ID", "")
    workflow = values.get("GITHUB_WORKFLOW", "")
    run_attempt = values.get("GITHUB_RUN_ATTEMPT", "")
    if run_attempt != "1":
        raise BudgetError("Workflow reruns are blocked from submitting additional QPU jobs.")
    if not run_id or not workflow:
        raise BudgetError("GitHub workflow identity is missing; refusing QPU access.")

    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    data = _load_ledger(path)
    _, cycle_start, cycle_end = _active_policy(data, current)
    reservation = next(
        (
            item for item in data["reservations"]
            if str(item.get("run_id")) == str(run_id)
            and item.get("workflow") == workflow
            and int(item.get("run_attempt", 0)) == 1
            and item.get("billing_cycle_start_utc") == cycle_start.isoformat()
            and item.get("billing_cycle_end_utc") == cycle_end.isoformat()
            and item.get("status") == "reserved"
        ),
        None,
    )
    if reservation is None:
        raise BudgetError(
            "No matching committed IBM QPU budget reservation exists for this workflow run. "
            "No hardware job may be submitted."
        )
    return reservation


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    reserve = subparsers.add_parser("reserve", help="reserve budget before hardware submission")
    reserve.add_argument("--workflow", default=os.environ.get("GITHUB_WORKFLOW", ""))
    reserve.add_argument("--run-id", default=os.environ.get("GITHUB_RUN_ID", ""))
    reserve.add_argument("--run-attempt", type=int, default=int(os.environ.get("GITHUB_RUN_ATTEMPT", "1")))
    reserve.add_argument("--jobs", type=int, required=True)
    reserve.add_argument("--shots", type=int, required=True)
    reserve.add_argument("--path", type=Path, default=DEFAULT_LEDGER)
    args = parser.parse_args()

    try:
        if args.command == "reserve":
            changed = reserve_budget(
                args.path,
                run_id=args.run_id,
                workflow=args.workflow,
                jobs=args.jobs,
                run_attempt=args.run_attempt,
                shots=args.shots,
            )
            print("Reservation already exists for this workflow run." if not changed else "Budget reservation written.")
            return 0
    except BudgetError as exc:
        print(f"IBM QPU BUDGET BLOCKED: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
