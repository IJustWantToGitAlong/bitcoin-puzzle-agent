#!/usr/bin/env python3
"""Free literature radar using Crossref public metadata; no AI API or claims of novelty."""
from __future__ import annotations
import json, os, sys, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.crossref.org/works"
QUERIES = [
    "computational group theory finite group actions orbit enumeration",
    "finite rings automorphism groups orbit classification",
    "Burnside process importance sampling orbit counting",
    "computational algebra open problems finite groups",
    "classification finite p-groups order p^8 computational",
]
TITLE = "Research Radar: literature leads for independent review"

def clean(value):
    if isinstance(value, list):
        return " ".join(str(x) for x in value if x)
    return str(value or "").strip()

def normalize(item):
    title = clean(item.get("title", [""])[0] if item.get("title") else "")
    doi = clean(item.get("DOI"))
    if not title or not doi:
        return None
    authors = []
    for author in item.get("author", [])[:5]:
        name = " ".join(x for x in [author.get("given"), author.get("family")] if x)
        if name:
            authors.append(name)
    date_parts = (item.get("published-print") or item.get("published-online") or item.get("created") or {}).get("date-parts", [[]])[0]
    year = str(date_parts[0]) if date_parts else "n.d."
    return {
        "title": title, "doi": doi, "url": "https://doi.org/" + doi,
        "authors": ", ".join(authors) or "Author metadata unavailable",
        "year": year, "container": clean(item.get("container-title", [""])[0] if item.get("container-title") else ""),
        "type": clean(item.get("type")),
    }

def fetch(query):
    params = urllib.parse.urlencode({"query": query, "rows": 8, "select": "title,DOI,author,published-print,published-online,created,container-title,type"})
    req = urllib.request.Request(API + "?" + params, headers={"User-Agent": "ProjectStewardResearchRadar/1.0 (mailto:research-radar@example.invalid)"})
    with urllib.request.urlopen(req, timeout=25) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return payload.get("message", {}).get("items", [])

def build_report(records, errors):
    lines = [
        "# Research Radar — literature leads",
        "",
        f"**Generated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "> Discovery aid only. Metadata search is not a systematic review, novelty check, or proof that a problem is open. Each lead requires full-text reading and expert assessment.",
        "",
        "## Search strategy",
        "",
    ]
    lines.extend("- " + q for q in QUERIES)
    lines += ["", f"## Records found: {len(records)}", ""]
    for i, item in enumerate(records, 1):
        lines += [
            f"### {i}. {item['title']}",
            f"- Authors: {item['authors']}",
            f"- Year: {item['year']}",
            f"- Venue: {item['container'] or 'not indexed'}",
            f"- DOI: [{item['doi']}]({item['url']})",
            f"- Type: {item['type'] or 'not indexed'}",
            "",
        ]
    lines += ["## Query errors", ""]
    lines.extend("- " + e for e in errors) if errors else lines.append("- None")
    lines += [
        "",
        "## Required human review before adopting a direction",
        "",
        "1. Read the full paper and references; record the exact theorem/problem and assumptions.",
        "2. Check whether the proposed finite family is already classified or reducible to known formulas.",
        "3. Ask an independent computational algebra researcher to assess novelty and significance.",
        "4. Define a reproducible computation whose output can be independently verified and whose scale justifies distributed resources.",
        "5. Do not describe any record below as an open problem unless the source explicitly says so and independent review confirms it.",
        "",
    ]
    return "\n".join(lines)

def main():
    found, errors = {}, []
    for query in QUERIES:
        try:
            for raw in fetch(query):
                item = normalize(raw)
                if item:
                    found[item["doi"].lower()] = item
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, KeyError) as exc:
            errors.append(f"{query}: {type(exc).__name__}: {exc}")
    records = sorted(found.values(), key=lambda x: (x["year"], x["title"]), reverse=True)
    report = build_report(records, errors)
    (ROOT / "research-radar-report.md").write_text(report, encoding="utf-8")
    print(report)
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        print("Issue sync skipped: GitHub context unavailable.")
        return 0
    url = f"https://api.github.com/repos/{repo}/issues?state=open&per_page=100"
    req = urllib.request.Request(url, headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","User-Agent":"project-steward-research-radar"})
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            issues = json.loads(response.read().decode())
        issue = next((x for x in issues if x.get("title") == TITLE and "pull_request" not in x), None)
        body = report + "\n\n_Automatically refreshed by the free Crossref metadata radar. Not a novelty assessment._"
        payload = {"body": body} if issue else {"title": TITLE, "body": body}
        data = json.dumps(payload).encode()
        endpoint = f"https://api.github.com/repos/{repo}/issues" + (f"/{issue['number']}" if issue else "")
        req = urllib.request.Request(endpoint, data=data, method="PATCH" if issue else "POST",
            headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","Content-Type":"application/json","User-Agent":"project-steward-research-radar"})
        with urllib.request.urlopen(req, timeout=20) as response:
            result = json.loads(response.read().decode())
        print(f"Research Radar issue: #{result['number']} {result['html_url']}")
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as exc:
        print(f"Research Radar issue sync failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
