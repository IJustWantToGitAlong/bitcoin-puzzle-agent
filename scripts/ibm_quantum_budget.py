"""Fail-closed IBM Open Plan budget gate for one conservative 28-day run."""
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
WINDOW_DAYS = 28
RUNTIME_CAP_SECONDS = 600
RESERVATION_SECONDS = 600
VERIFICATION_MAX_AGE_HOURS = 24
MAX_WORKFLOW_RUNS_PER_WINDOW = 1
ALLOWED_WORKFLOW = "IBM Quantum Bell-State Tomography"
ALLOWED_BACKEND = "ibm_kingston"
ALLOWED_JOBS = 5
ALLOWED_SHOTS = 107_520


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


def _active_policy(data: dict[str, Any], now: datetime) -> dict[str, Any]:
    policy = data["policy"]
    if policy.get("enabled") is not True:
        raise BudgetError(
            "IBM QPU submissions are LOCKED. Verify the IBM usage dashboard and "
            "configure reports/ibm_quantum_budget.json before enabling hardware runs."
        )

    fixed = {
        "quota_window_days": WINDOW_DAYS,
        "rolling_window_runtime_cap_seconds": RUNTIME_CAP_SECONDS,
        "runtime_reservation_seconds": RESERVATION_SECONDS,
        "verification_max_age_hours": VERIFICATION_MAX_AGE_HOURS,
        "max_workflow_runs_per_window": MAX_WORKFLOW_RUNS_PER_WINDOW,
        "allowed_workflow": ALLOWED_WORKFLOW,
        "allowed_backend": ALLOWED_BACKEND,
        "allowed_jobs_per_run": ALLOWED_JOBS,
        "allowed_total_shots_per_run": ALLOWED_SHOTS,
        "max_jobs_per_window": ALLOWED_JOBS,
        "max_total_shots_per_window": ALLOWED_SHOTS,
        "max_jobs_per_run": ALLOWED_JOBS,
        "max_total_shots_per_run": ALLOWED_SHOTS,
    }
    for key, expected in fixed.items():
        if policy.get(key) != expected:
            raise BudgetError(
                f"IBM budget policy {key} must remain at the guarded value {expected!r}."
            )

    verified = _parse_time(policy.get("verified_at_utc"), "verified_at_utc")
    age = now - verified
    if age < timedelta(minutes=-5) or age > timedelta(hours=VERIFICATION_MAX_AGE_HOURS):
        raise BudgetError(
            "IBM remaining-usage verification is stale or future-dated (maximum age: "
            f"{VERIFICATION_MAX_AGE_HOURS} hours). Recheck the IBM dashboard."
        )
    remaining = policy.get("verified_remaining_runtime_seconds")
    if (
        isinstance(remaining, bool)
        or not isinstance(remaining, int)
        or not 0 <= remaining <= RUNTIME_CAP_SECONDS
    ):
        raise BudgetError("Verified IBM remaining runtime must be an integer from 0 to 600 seconds.")
    return policy


def _recent_reservations(data: dict[str, Any], now: datetime) -> list[dict[str, Any]]:
    cutoff = now - timedelta(days=WINDOW_DAYS)
    recent = []
    for item in data["reservations"]:
        reserved_at = _parse_time(item.get("reserved_at_utc"), "reservation.reserved_at_utc")
        if reserved_at > now + timedelta(minutes=5):
            raise BudgetError("A reservation is future-dated; reconcile the ledger before QPU use.")
        if reserved_at >= cutoff:
            recent.append(item)
    return recent


def reserve_budget(
    path: Path,
    *,
    run_id: str,
    workflow: str,
    backend: str,
    jobs: int,
    shots: int,
    run_attempt: int = 1,
    now: datetime | None = None,
) -> bool:
    """Reserve the entire free-window allowance before one guarded QPU run."""
    if not run_id or not workflow:
        raise BudgetError("GITHUB_RUN_ID and GITHUB_WORKFLOW are required.")
    if run_attempt != 1:
        raise BudgetError("Workflow reruns are blocked from submitting additional QPU jobs; reconcile the prior reservation first.")
    if jobs < 1 or shots < 1:
        raise BudgetError("Declared QPU job and shot counts must both be positive.")
    if workflow != ALLOWED_WORKFLOW:
        raise BudgetError(f"Workflow {workflow!r} is not allowlisted for IBM QPU use.")
    if backend != ALLOWED_BACKEND:
        raise BudgetError(f"Backend {backend!r} is not allowlisted; only {ALLOWED_BACKEND} is authorized.")
    if jobs != ALLOWED_JOBS or shots != ALLOWED_SHOTS:
        raise BudgetError(
            f"The only authorized workload is {ALLOWED_JOBS} jobs and {ALLOWED_SHOTS} total shots "
            "(5 repetitions × 21 circuits × 1,024 shots); "
            f"requested {jobs} jobs and {shots} shots."
        )

    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    data = _load_ledger(path)
    policy = _active_policy(data, current)

    existing = next(
        (item for item in data["reservations"] if str(item.get("run_id")) == str(run_id)),
        None,
    )
    if existing is not None:
        expected = {
            "workflow": workflow,
            "backend": backend,
            "run_attempt": run_attempt,
            "jobs": jobs,
            "shots": shots,
            "reserved_runtime_seconds": RESERVATION_SECONDS,
            "status": "reserved",
        }
        for key, value in expected.items():
            if existing.get(key) != value:
                raise BudgetError(
                    f"Run {run_id} already has a different budget reservation; refusing to reuse it."
                )
        return False

    verified_remaining = int(policy.get("verified_remaining_runtime_seconds", 0))
    if verified_remaining < RESERVATION_SECONDS:
        raise BudgetError(
            f"Insufficient verified IBM runtime remaining: {verified_remaining}s available, "
            f"{RESERVATION_SECONDS}s must be reserved. No QPU job was submitted."
        )

    recent = _recent_reservations(data, current)
    runs_reserved = len(recent)
    jobs_reserved = sum(int(item.get("jobs", 0)) for item in recent)
    shots_reserved = sum(int(item.get("shots", 0)) for item in recent)
    runtime_reserved = sum(int(item.get("reserved_runtime_seconds", 0)) for item in recent)

    if runs_reserved + 1 > MAX_WORKFLOW_RUNS_PER_WINDOW:
        raise BudgetError(
            f"28-day rolling-window workflow cap reached "
            f"({runs_reserved}/{MAX_WORKFLOW_RUNS_PER_WINDOW} already reserved). "
            "No QPU job was submitted."
        )
    if jobs_reserved + jobs > ALLOWED_JOBS:
        raise BudgetError("28-day rolling-window QPU job cap would be exceeded. No QPU job was submitted.")
    if shots_reserved + shots > ALLOWED_SHOTS:
        raise BudgetError("28-day rolling-window shot cap would be exceeded. No QPU job was submitted.")
    if runtime_reserved + RESERVATION_SECONDS > RUNTIME_CAP_SECONDS:
        raise BudgetError("28-day rolling-window runtime reservation cap would be exceeded. No QPU job was submitted.")

    reservation = {
        "run_id": str(run_id),
        "workflow": workflow,
        "backend": backend,
        "run_attempt": run_attempt,
        "jobs": jobs,
        "shots": shots,
        "reserved_runtime_seconds": RESERVATION_SECONDS,
        "reserved_at_utc": current.isoformat(),
        "status": "reserved",
        "note": "Full 600-second allowance reserved before submission; never automatically refunded. Reconcile against IBM dashboard.",
    }
    data["reservations"].append(reservation)
    policy["verified_remaining_runtime_seconds"] = verified_remaining - RESERVATION_SECONDS
    policy["last_reservation_run_id"] = str(run_id)
    policy["last_reservation_at_utc"] = current.isoformat()

    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
        temp_name = handle.name
    os.replace(temp_name, path)

    github_env = os.environ.get("GITHUB_ENV")
    # Only a reservation against the repository's real shared ledger in a
    # GitHub Actions job may authorize later hardware steps. Unit tests use
    # temporary ledgers; exporting their synthetic reservation would leak a
    # false-positive authorization into subsequent workflow steps.
    if (
        github_env
        and os.environ.get("GITHUB_ACTIONS") == "true"
        and path.resolve() == DEFAULT_LEDGER.resolve()
    ):
        with open(github_env, "a", encoding="utf-8") as handle:
            handle.write("IQP_BUDGET_RESERVED=1\n")
            handle.write(f"IQP_BUDGET_RESERVATION_RUN_ID={run_id}\n")

    print(
        f"PASS: reserved {RESERVATION_SECONDS}s of IBM runtime for {jobs} job(s) "
        f"and {shots} shot(s). Remaining verified allowance: "
        f"{verified_remaining - RESERVATION_SECONDS}s."
    )
    print("One workflow run is permitted per 28-day rolling window; no automatic refund.")
    return True


def require_reservation(
    path: Path = DEFAULT_LEDGER,
    *,
    env: dict[str, str] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Verify the exact workflow/backend reservation before initializing Qiskit."""
    values = env if env is not None else os.environ
    if values.get("GITHUB_ACTIONS") != "true":
        raise BudgetError("IBM hardware scripts must run through the guarded GitHub Actions workflow.")
    run_id = values.get("GITHUB_RUN_ID", "")
    workflow = values.get("GITHUB_WORKFLOW", "")
    run_attempt = values.get("GITHUB_RUN_ATTEMPT", "")
    backend = values.get("IQP_BACKEND", "")
    if run_attempt != "1":
        raise BudgetError("Workflow reruns are blocked from submitting additional QPU jobs.")
    if not run_id or not workflow:
        raise BudgetError("GitHub workflow identity is missing; refusing QPU access.")

    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    data = _load_ledger(path)
    _active_policy(data, current)
    if workflow != ALLOWED_WORKFLOW or backend != ALLOWED_BACKEND:
        raise BudgetError("This workflow/backend combination is not allowlisted for IBM QPU use.")

    recent = _recent_reservations(data, current)
    reservation = next(
        (
            item for item in recent
            if str(item.get("run_id")) == str(run_id)
            and item.get("workflow") == workflow
            and item.get("backend") == backend
            and int(item.get("run_attempt", 0)) == 1
            and int(item.get("jobs", 0)) == ALLOWED_JOBS
            and int(item.get("shots", 0)) == ALLOWED_SHOTS
            and int(item.get("reserved_runtime_seconds", 0)) == RESERVATION_SECONDS
            and item.get("status") == "reserved"
        ),
        None,
    )
    if reservation is None:
        raise BudgetError(
            "No matching committed IBM QPU budget reservation exists for this workflow run/backend. "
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
    reserve.add_argument("--backend", default=os.environ.get("IQP_BACKEND", ""))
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
                backend=args.backend,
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
