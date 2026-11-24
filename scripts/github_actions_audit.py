"""Snapshot recent GitHub Actions runs, jobs, and artifact metadata via gh api.

This is a read-only audit. It does not dispatch, cancel, or modify workflows.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable


def _gh_api(endpoint: str) -> dict[str, Any]:
    completed = subprocess.run(
        ["gh", "api", endpoint],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ.copy(),
    )
    return json.loads(completed.stdout)


def build_audit(
    api_get: Callable[[str], dict[str, Any]],
    repository: str,
    limit: int = 12,
) -> dict[str, Any]:
    if not repository or "/" not in repository:
        raise ValueError("repository must be owner/name")
    if not isinstance(limit, int) or not 1 <= limit <= 50:
        raise ValueError("limit must be an integer from 1 to 50")

    runs_payload = api_get(f"repos/{repository}/actions/runs?per_page={limit}")
    raw_runs = runs_payload.get("workflow_runs", [])[:limit]
    runs: list[dict[str, Any]] = []
    active_jobs: list[dict[str, Any]] = []
    failed_jobs: list[dict[str, Any]] = []
    artifacts: list[dict[str, Any]] = []
    api_errors: list[dict[str, Any]] = []

    for run in raw_runs:
        run_id = run.get("id")
        if not isinstance(run_id, int):
            api_errors.append({"scope": "run", "message": "run without integer id"})
            continue
        item: dict[str, Any] = {
            "run_id": run_id,
            "run_number": run.get("run_number"),
            "run_attempt": run.get("run_attempt"),
            "workflow_id": run.get("workflow_id"),
            "workflow_name": run.get("name"),
            "display_title": run.get("display_title"),
            "event": run.get("event"),
            "status": run.get("status"),
            "conclusion": run.get("conclusion"),
            "created_at": run.get("created_at"),
            "updated_at": run.get("updated_at"),
            "run_started_at": run.get("run_started_at"),
            "head_branch": run.get("head_branch"),
            "head_sha": run.get("head_sha"),
            "html_url": run.get("html_url"),
            "jobs": [],
            "artifacts": [],
        }
        try:
            job_payload = api_get(
                f"repos/{repository}/actions/runs/{run_id}/jobs?per_page=100"
            )
            for job in job_payload.get("jobs", []):
                job_item = {
                    "job_id": job.get("id"),
                    "name": job.get("name"),
                    "status": job.get("status"),
                    "conclusion": job.get("conclusion"),
                    "started_at": job.get("started_at"),
                    "completed_at": job.get("completed_at"),
                    "html_url": job.get("html_url"),
                    "runner_name": job.get("runner_name"),
                    "steps": [
                        {
                            "name": step.get("name"),
                            "status": step.get("status"),
                            "conclusion": step.get("conclusion"),
                        }
                        for step in job.get("steps", [])
                    ],
                }
                item["jobs"].append(job_item)
                if job_item["status"] in {"queued", "in_progress", "waiting", "pending"}:
                    active_jobs.append({"run_id": run_id, **job_item})
                if job_item["conclusion"] in {
                    "failure", "timed_out", "startup_failure", "action_required"
                }:
                    failed_jobs.append({"run_id": run_id, **job_item})
        except Exception as exc:  # retain the run snapshot if one detail endpoint fails
            item["jobs_error"] = str(exc)
            api_errors.append({"scope": "jobs", "run_id": run_id, "message": str(exc)})

        try:
            artifact_payload = api_get(
                f"repos/{repository}/actions/runs/{run_id}/artifacts?per_page=100"
            )
            for artifact in artifact_payload.get("artifacts", []):
                artifact_item = {
                    "artifact_id": artifact.get("id"),
                    "name": artifact.get("name"),
                    "size_in_bytes": artifact.get("size_in_bytes"),
                    "expired": artifact.get("expired"),
                    "created_at": artifact.get("created_at"),
                    "expires_at": artifact.get("expires_at"),
                }
                item["artifacts"].append(artifact_item)
                artifacts.append({"run_id": run_id, **artifact_item})
        except Exception as exc:
            item["artifacts_error"] = str(exc)
            api_errors.append({"scope": "artifacts", "run_id": run_id, "message": str(exc)})

        runs.append(item)

    return {
        "schema_version": 1,
        "snapshot_utc": datetime.now(timezone.utc).isoformat(),
        "repository": repository,
        "runs_requested": limit,
        "runs_returned": len(runs),
        "runs": runs,
        "active_jobs": active_jobs,
        "failed_jobs": failed_jobs,
        "artifacts": artifacts,
        "api_errors": api_errors,
        "limitations": [
            "This is a read-only snapshot taken while the current workflow may still be in progress.",
            "Job logs are not copied into the report; use run_id/job_id to retrieve full logs when diagnosing failures.",
            "Only the most recent requested runs and the first 100 jobs/artifacts per run are included.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY"))
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--output", type=Path, default=Path("reports/github_actions_audit.json"))
    args = parser.parse_args()
    if not args.repository:
        parser.error("--repository or GITHUB_REPOSITORY is required")
    report = build_audit(_gh_api, args.repository, args.limit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "runs_returned": report["runs_returned"],
        "active_jobs": len(report["active_jobs"]),
        "failed_jobs": len(report["failed_jobs"]),
        "artifacts": len(report["artifacts"]),
        "api_errors": len(report["api_errors"]),
        "output": str(args.output),
    }, indent=2))
    return 0 if not report["api_errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
