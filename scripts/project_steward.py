#!/usr/bin/env python3
"""Deterministic, no-LLM project steward for the BOINC research prototype.

The steward audits explicit project gates, runs no network calls except the
GitHub Issues API used to maintain one persistent next-steps issue, and never
submits BOINC work or changes repository visibility/licensing.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = os.environ.get("GITHUB_REPOSITORY", "")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
API = f"https://api.github.com/repos/{REPO}/issues"
ISSUE_TITLE = "Project Steward: research and engineering next steps"


def read(path: str) -> str:
    p = ROOT / path
    return p.read_text(encoding="utf-8") if p.exists() else ""


def api(method: str, url: str, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        url, data=data, method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {TOKEN}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "project-steward-agent",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        raw = response.read()
        return json.loads(raw) if raw else None


def main() -> int:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    tests = os.environ.get("TEST_STATUS", "not-run")
    container = os.environ.get("CONTAINER_STATUS", "not-run")
    fit = read("docs/BOINC-CENTRAL-FIT-ASSESSMENT.md")
    math_note = read("docs/GENERAL-MODULUS-ORBIT-CLASSIFICATION.md")
    benchmark = read("docs/BOINC-CENTRAL-RESEARCH-FIT-BENCHMARK.md")
    license_files = [p.name for p in ROOT.glob("LICENSE*")]

    gates = {
        "Automated unit tests": tests,
        "Container image build": container,
        "BOINC scientific-fit decision documented": "No-go for submission today" in fit,
        "General-modulus orbit classification documented": bool(math_note),
        "External research benchmark documented": bool(benchmark),
        "Owner-approved open-source license": "present" if license_files else "not approved / absent",
        "Independent open research question": "not established (requires subject-matter review)",
    }

    blockers = []
    if tests != "success":
        blockers.append("Repair the failing or unrun unit-test step before further development.")
    if container != "success":
        blockers.append("Repair the container build before relying on the BOINC packaging prototype.")
    if not license_files:
        blockers.append("Owner decision required: choose whether to create a separate public research repository and approve a compatible open-source license. Do not change visibility or license automatically.")
    blockers.append("Research gate: identify a precise, genuinely open mathematical question; obtain independent subject-matter review and a documented reduction before designing volunteer jobs.")
    blockers.append("Validation gate: design independent/redundant result checking for the future research computation.")
    blockers.append("BOINC gate: request a preliminary BOINC Central suitability opinion only after the scientific question, public release plan, and validation design are ready.")

    lines = [
        "# Project Steward report",
        "",
        f"**Generated:** {now}",
        f"**Repository:** {REPO or 'local checkout'}",
        "",
        "## Automated checks",
        "",
        "| Check | Result |",
        "|---|---|",
    ]
    lines.extend(f"| {name} | {value} |" for name, value in gates.items())
    lines += [
        "",
        "## Recommended next actions (priority order)",
        "",
    ]
    lines.extend(f"{i}. {item}" for i, item in enumerate(blockers, 1))
    lines += [
        "",
        "## Agent boundaries",
        "",
        "- This is a deterministic project-maintenance agent, not an autonomous mathematician.",
        "- It does not invent or assert a novel research problem.",
        "- It does not modify source code, merge branches, publish the repository, select a license, contact researchers, spend money, or submit BOINC jobs.",
        "- Human approval remains required for research claims, licensing, public release, external contact, and volunteer-computing submissions.",
        "",
    ]
    report = "\n".join(lines)
    out = ROOT / "project-steward-report.md"
    out.write_text(report, encoding="utf-8")
    print(report)

    if not TOKEN or not REPO:
        print("GitHub issue sync skipped: token/repository context unavailable.")
        return 0

    try:
        existing = api("GET", API + "?state=open&per_page=100")
        issue = next((x for x in existing if x.get("title") == ISSUE_TITLE and "pull_request" not in x), None)
        body = report + "\n\n_This single tracking issue is maintained automatically by the Project Steward workflow._"
        if issue:
            api("PATCH", f"{API}/{issue['number']}", {"body": body})
            print(f"Updated existing tracking issue #{issue['number']}.")
        else:
            created = api("POST", API, {"title": ISSUE_TITLE, "body": body})
            print(f"Created tracking issue #{created['number']}.")
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as exc:
        print(f"GitHub issue sync failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
