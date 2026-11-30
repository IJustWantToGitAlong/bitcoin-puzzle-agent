# Project Steward Agent

The Project Steward is a free, deterministic GitHub Actions agent that keeps the BOINC research prototype moving through repeatable checks and a persistent next-steps tracker.

## Schedule and operation

- Runs every Monday at 15:00 UTC.
- Can also be started manually from the GitHub Actions tab.
- Runs automatically when its own code, the BOINC fit assessment, orbit classification, research benchmark, or core orbit tests change on the working branch.
- Runs the BUDA unit tests and builds the local worker container.
- Produces a Markdown report as a 30-day workflow artifact.
- Creates one GitHub issue titled **Project Steward: research and engineering next steps**, then updates that same open issue on subsequent runs rather than creating weekly duplicates.
- Reports test/build failures and maintains the explicit research, independent-validation, licensing, and BOINC application gates.

## Cost and permissions

The agent uses GitHub-hosted Actions and the repository-provided GITHUB_TOKEN; it does not call a paid AI API or provision cloud resources. GitHub Actions usage remains subject to the repository/account's included Actions quota and GitHub's policies. It has contents: read and issues: write permissions only.

## Deliberate limits

This is an operational project steward, not an autonomous mathematician or code-writing agent. It does not:
- invent, validate, or claim a novel mathematical problem;
- modify source code or commit changes;
- merge pull requests or change repository visibility;
- choose or add an open-source license;
- contact researchers or BOINC Central;
- submit volunteer jobs or spend money;
- access Bitcoin private keys, wallet secrets, or transaction-signing material.

The agent's research recommendation is intentionally conservative: the current orbit task remains a local engineering demonstration. A human and an independent subject-matter reviewer must establish a genuine open question before a new BOINC workload is proposed.

## Troubleshooting

If the workflow cannot create/update its tracking issue, check the repository's Actions setting for workflow permissions. The workflow requests only issue-write permission; it does not need broad repository write access. A failed issue-sync step is reported in the workflow log. A failed unit test or container build causes the workflow to finish as failed after the report has been generated.
