# Research Discovery Radar

The Research Discovery Radar is a free, deterministic literature-metadata scout. It queries Crossref's public works API weekly for four fixed topic phrases, deduplicates records by DOI, and refreshes one GitHub issue with bibliographic leads.

## Schedule

- Wednesdays at 16:00 UTC, plus manual dispatch and relevant code changes.
- Unit tests validate metadata normalization and the report's research caveats without network access.
- Each successful run uploads a 90-day Markdown report and refreshes the persistent issue **Research Radar: literature leads for independent review**.

## Scope and limitations

- Uses Crossref bibliographic metadata only; it does not retrieve or read full papers.
- Search ranking and query coverage are incomplete. Absence from a report is not evidence that no relevant work exists.
- It cannot determine whether a problem is open, novel, important, or computationally suitable.
- A DOI record is a lead, not an endorsement or a research direction.
- Human review must read the full work, inspect its references, verify assumptions and prior results, and obtain independent subject-matter feedback.
- It does not contact authors, submit proposals, launch BOINC jobs, or make code changes.

## Initial search areas

1. Computational group theory and finite group actions.
2. Finite rings and automorphism-group orbit classification.
3. Burnside-process and sampling-based orbit counting.
4. Computational algebra and finite-group research problems.

These are search areas, not claims of open problems. The existing finite-ring six-map orbit classification remains a solved benchmark and is not promoted as a volunteer-science task.
