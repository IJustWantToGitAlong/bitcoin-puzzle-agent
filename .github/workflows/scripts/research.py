
import csv
import hashlib
import io
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://lotterypuzzle.org/data/puzzles.csv"
ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"

def main():
    request = urllib.request.Request(
        URL,
        headers={"User-Agent": "BitcoinPuzzleResearchAgent/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read()

    digest = hashlib.sha256(raw).hexdigest()
    rows = list(csv.DictReader(
        io.StringIO(raw.decode("utf-8-sig"))
    ))

    if not rows:
        raise RuntimeError("No puzzle records were downloaded.")

    ids = [row.get("id", "").strip() for row in rows]
    solved = [
        row for row in rows
        if row.get("status", "").strip().lower() == "solved"
    ]
    unsolved = [
        row for row in rows
        if row.get("status", "").strip().lower() == "unsolved"
    ]

    target = next(
        (row for row in rows
         if row.get("id", "").strip() == "71"),
        None
    )

    lines = [
        "# Bitcoin Puzzle Research Report",
        "",
        f"Run time (UTC): {datetime.now(timezone.utc).isoformat()}",
        f"Source: {URL}",
        f"Dataset SHA-256: `{digest}`",
        f"Total records: {len(rows)}",
        f"Unique record IDs: {len(set(ids))}",
        f"Marked solved: {len(solved)}",
        f"Marked unsolved: {len(unsolved)}",
        "",
        "## Puzzle #71",
        "",
    ]

    if target:
        lines += [
            f"Catalog status: {target.get('status', 'unknown')}",
            f"Address in catalog: {target.get('address', 'not provided')}",
            f"Range start: {target.get('range_start_hex', 'not provided')}",
            f"Range end: {target.get('range_end_hex', 'not provided')}",
        ]
    else:
        lines.append("Puzzle #71 was not found in this dataset.")

    lines += [
        "",
        "## Research notes",
        "",
        "- This is a public-data monitoring report, not a key-finding result.",
        "- A changed dataset hash means the downloaded file changed; it does not prove a puzzle was solved.",
        "- Verify important claims against independent evidence and the blockchain.",
        "- Historical solved puzzles do not reliably predict an unsolved private key.",
        "- Never store wallet secrets or private keys in this repository.",
        "",
    ]

    REPORTS.mkdir(parents=True, exist_ok=True)
    report = "\n".join(lines)
    (REPORTS / "latest.md").write_text(report, encoding="utf-8")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (REPORTS / f"run-{stamp}.md").write_text(report, encoding="utf-8")
    print(report)

if __name__ == "__main__":
    main()
