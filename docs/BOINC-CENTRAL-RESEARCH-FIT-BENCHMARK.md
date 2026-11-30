# BOINC Central research-fit benchmark

**Purpose:** Compare the current orbit prototype with examples currently listed by BOINC Central, and identify the most credible next route. This is research planning, not an application or endorsement.

## What BOINC Central currently asks for

The official researcher page says independent researchers are eligible; university or laboratory affiliation is not mandatory. The project must nevertheless have a scientific or nonprofit goal, open-source software, public conclusions, and public unencrypted input/output data. The workload should have many independent jobs, typically lasting a few minutes to a day, and fit ordinary volunteer computers.

Official page: https://boinc.berkeley.edu/central/scientist.php

## Examples from the current BOINC Central application catalog

Catalog checked 2026-11-30: https://boinc.berkeley.edu/central/show_apps.php

### Dimension subgroups — a useful model of real mathematical research

BOINC Central lists work on the dimension-subgroup problem (Kourovka Notebook problem 20.84). The public project repository `https://github.com/ispacex/dimension-subrings` describes the open question as whether D_5(G) is contained in gamma_4(G) for every group G. It gives a mathematical reduction to finite 2-groups of class 3, records exact computations through order 2^11, and describes the next 2^12 search as a large independent-job workload.

The repository's BOINC documentation explains why its jobs are independent, how a piece is packaged, how results are replicated because the BUDA validator is trivial, and how outputs are compared byte-for-byte and checked against a manifest. Its case473 work also records a pilot of 4,948 pairs taking 12.4 core-hours and a proposed next stage of 55,012 pairs.

This is a much stronger research model than our fixed orbit histogram because it connects computation to a named open mathematical problem, a proved reduction, carefully scoped finite cases, exact outputs, and independent checking. It is someone else's research project and code; we must not claim it as ours or submit it under our identity.

Useful public materials:

- Project overview and mathematical question: https://github.com/ispacex/dimension-subrings
- BOINC job architecture: https://github.com/ispacex/dimension-subrings/blob/main/boinc/README.md
- Case473 BOINC job architecture and pilot: https://github.com/ispacex/dimension-subrings/blob/main/boinc/case473/README.md

### Boolean chains

BOINC Central lists a search for shortest Boolean chains for specific functions, inspired by Knuth's work. This is another example of a bounded combinatorial search connected to a recognizable mathematical/computer-science problem, rather than a repeat of a known answer.

### Repeat-only test jobs

The catalog explicitly labels D48-24-test-only as a repeat problem whose results are already known and says it has no scientific value; it exists only for application debugging. This is directly analogous to our present orbit enumeration if it is presented as the scientific deliverable.

## Fit comparison

| Criterion | Our orbit prototype | Stronger BOINC examples |
|---|---|---|
| Scientific question | Fixed orbit distribution already has a closed-form derivation | Named open problem or active mathematical search |
| Why compute is needed | Not established; width 12 runs locally in seconds | Large finite search tied to a proved reduction or meaningful search objective |
| Independent jobs | Yes, technically partitionable | Yes, naturally independent search pieces |
| Result checking | Interval coverage and formula checks; local replica tests not yet integrated | Explicit replicas, deterministic outputs, manifests, independent collection checks |
| Public research release | Repository private; license not approved | Public source and technical documentation |

## Recommended next route

1. Keep the orbit worker as a local BUDA engineering demonstration. Do not submit it as a science application.
2. Prefer collaboration or contribution to an existing, legitimate mathematical project over inventing an artificial problem. The dimension-subgroups project is a particularly clear example of the mathematical and engineering standard, but any collaboration must be invited/authorized by its maintainers.
3. If pursuing an original project, first identify a precise open question and prove a reduction to a finite, reproducible computation. Have a subject-matter mathematician review it before building a BOINC workload.
4. For any future workload, use deterministic job inputs, version-pinned software, result hashes, duplicate/replica execution, a manifest, missing/mismatch resubmission, and an independent result verifier.
5. Only then prepare a separate public repository and contact BOINC Central for a suitability review.

## Boundaries

- No private-key, wallet, transaction-signing, or Bitcoin Puzzle 71 search is included.
- No paid cloud or quantum-computing service is proposed.
- No external researcher has been contacted and no contribution or reuse of another project's code has been initiated.
- No repository has been made public and no volunteer jobs have been submitted.