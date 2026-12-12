 
import csv
from collections import Counter
import hashlib
import io
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
STATE_FILE = REPORTS / "state.json"
LATEST_FILE = REPORTS / "latest.md"
URL = "https://lotterypuzzle.org/data/puzzles.csv"
TARGET_ID = "71"
TARGET_ADDRESS = "1PWo3JeB9jrGwfHDNpdGK54CRas7fsVzXU"


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def parse_catalog(raw):
    """Decode and validate the public puzzle CSV before trusting its rows."""
    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))

    if not reader.fieldnames:
        raise ValueError("Dataset has no CSV header.")
    if len(reader.fieldnames) != len(set(reader.fieldnames)):
        raise ValueError("Dataset contains duplicate CSV column names.")

    required = {"id", "status", "address"}
    if not required.issubset(set(reader.fieldnames)):
        raise ValueError(
            "Unexpected CSV columns: " + ", ".join(reader.fieldnames)
        )

    rows = list(reader)
    if not rows:
        raise ValueError("Dataset contains no records.")

    for row_number, row in enumerate(rows, start=1):
        if None in row or any(row.get(column) is None for column in required):
            raise ValueError(
                f"Malformed CSV record at data row {row_number}: column count mismatch."
            )
    return rows


def read_state():
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    state = read_state()
    now = utc_now()

    request = urllib.request.Request(
        URL,
        headers={"User-Agent": "BitcoinPuzzleResearchAgent/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read()

        digest = hashlib.sha256(raw).hexdigest()
        # Validate the complete CSV structure before deriving report data.
        rows = parse_catalog(raw)

        ids = [row.get("id", "").strip() for row in rows]
        id_counts = Counter(item for item in ids if item)
        duplicate_ids = sorted(
            item for item, count in id_counts.items() if count > 1
        )

        solved = [
            row for row in rows
            if row.get("status", "").strip().lower() == "solved"
        ]
        unsolved = [
            row for row in rows
            if row.get("status", "").strip().lower() == "unsolved"
        ]

        target_matches = [
            row for row in rows
            if row.get("id", "").strip() == TARGET_ID
        ]
        # Never silently select one record if the source duplicates the target.
        target = target_matches[0] if len(target_matches) == 1 else None

        changed = digest != state.get("last_sha256")
        previous_success = state.get("last_success_utc", "None recorded")

        lines = [
            "# Bitcoin Puzzle Research Report",
            "",
            f"Last successful check (UTC): {now}",
            f"Source: {URL}",
            f"Dataset SHA-256: `{digest}`",
            f"Dataset changed since previous successful check: {changed}",
            f"Total records: {len(rows)}",
            f"Unique non-empty IDs: {len(id_counts)}",
            f"Duplicate IDs detected: {len(duplicate_ids)}",
            f"Puzzle #71 records found: {len(target_matches)}",
            f"Marked solved in source: {len(solved)}",
            f"Marked unsolved in source: {len(unsolved)}",
            f"Previous successful check (UTC): {previous_success}",
            "",
            "## Puzzle #71",
            "",
        ]

        if len(target_matches) > 1:
            lines.append("Puzzle #71 source record is ambiguous: duplicate target IDs detected; no record was selected.")
        elif target:
            address = target.get("address", "").strip()
            lines += [
                f"Catalog status: {target.get('status', 'unknown')}",
                f"Address in catalog: {address or 'not provided'}",
                f"Expected address matches: {address == TARGET_ADDRESS}",
                f"Range start: {target.get('range_start_hex', 'not provided')}",
                f"Range end: {target.get('range_end_hex', 'not provided')}",
            ]
        else:
            lines.append("Puzzle #71 was not found in the downloaded dataset.")

        lines += [
            "",
            "## Validation and limitations",
            "",
            "- This program monitors public catalog data only.",
            "- A changed file hash does not prove a puzzle was solved.",
            "- Puzzle status and address must be independently verified.",
            "- Duplicate IDs are flagged rather than silently removed.",
            "- This program does not search for, derive, or store private keys.",
            "- It does not prove that any Bitcoin reward is claimable.",
            "",
        ]

        report = "\n".join(lines)
        LATEST_FILE.write_text(report + "\n", encoding="utf-8")

        state.update({
            "last_success_utc": now,
            "last_sha256": digest,
            "last_record_count": len(rows),
            "last_error": None,
        })
        STATE_FILE.write_text(
            json.dumps(state, indent=2) + "\n",
            encoding="utf-8"
        )

        print(report)

    except Exception as exc:
        state["last_error_utc"] = now
        state["last_error"] = f"{type(exc).__name__}: {exc}"
        STATE_FILE.write_text(
            json.dumps(state, indent=2) + "\n",
            encoding="utf-8"
        )
        print("Research check failed:", state["last_error"])
        raise


if __name__ == "__main__":
    main()
