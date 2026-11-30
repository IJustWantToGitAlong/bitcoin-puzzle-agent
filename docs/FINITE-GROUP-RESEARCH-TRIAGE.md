# Initial literature triage — candidate directions

This is a research-planning note, not a claim that the repository has a novel result or is ready for BOINC. The existing six-map finite-ring orbit task remains a solved local engineering benchmark.

## Candidate A — groups of order p^8

Bettina Eick's 2025 open-access survey explicitly lists “Determine the groups of order p^8” as Problem 7 and says the problem is highly challenging and should use computational and symbolic methods.

- Survey: https://doi.org/10.1007/s10208-024-09688-1
- Source passage: Section 7, Problem 7.
- Initial fit: potentially strong computational-group-theory direction, but the scope “all primes p” is far too broad for an unreviewed BOINC proposal.
- Required next work: determine which primes/orders are already classified; identify a tractable, mathematically meaningful subfamily; inspect the p-group generation algorithm and available GAP/Magma libraries; estimate task sizes and dependency structure; obtain expert review.
- No computation or claim of novelty is authorized by this note.

## Candidate B — groups of order p^n q for n ≤ 7

The same survey lists this as Problem 6. It notes that Eick and Moede counted groups for n ≤ 5 but did not list them, and proposes constructive listings and extension to n = 6, 7.

- Survey: https://doi.org/10.1007/s10208-024-09688-1
- Initial fit: potentially a symbolic/constructive algebra project, but its parameterized nature and existing partial theory need careful scoping.
- Required next work: read Eick–Moede's paper, inspect LiePRing/GAP support, and find out whether later work has advanced the problem.

## Candidate C — double Burnside algebra structure

A 2016 Oberwolfach report states that describing the rational double Burnside algebra Q B(G,G) is wide open in general, and reports computational work constructing mark homomorphisms and low-dimensional faithful representations.

- Report: https://doi.org/10.4171/OWR/2016/37 (Goetz Pfeiffer contribution, pp. 2157–2158).
- Initial fit: related to orbit/Burnside-ring mathematics, but likely requires substantial representation-theoretic expertise and a much narrower group family.
- Required next work: check current literature since 2016 and identify a specific finite-group family where computations could test a concrete conjecture.

## Important correction: do not revive the p^10 = 1024 task

The 2025 survey still lists completing groups of order 1024 as Problem 4, but David Burrell's 2023 PhD dissertation says it completed the classification of groups of orders 2^10, 3^9, and 2·3^8. His 2022 note reports 49,487,367,289 groups of order 1024, and his GRPS1024 GAP library provides a public computational artifact. Therefore the 1024 problem needs status reconciliation with the dissertation and library before anyone treats the survey's older wording as current. Do not build a BOINC task for it.

- Dissertation: https://ufdcimages.uflib.ufl.edu/UF/E0/05/97/47/00001/Burrell_D.pdf
- Enumeration note: https://doi.org/10.1080/00927872.2021.2006680
- GAP library: https://davidburrell.github.io/GRPS1024/

## Recommended priority

1. Start with Candidate A (p^8 groups) as a literature-review target, not as an approved project.
2. Verify the 2025 survey's Problem 7 against work published through 2026, including current GAP packages and preprints.
3. Obtain an independent specialist's view before coding a new computational kernel.
4. Only after that, decide whether the task decomposes into many independent, checkable jobs suitable for BOINC Central.

## Go/no-go gates

- Current open status verified against post-survey literature.
- Exact theorem, conjecture, family, and assumptions documented.
- Reproducible baseline from GAP or another established system.
- Independent validation and deterministic output checks.
- Workload estimate showing genuine volunteer-compute benefit.
- Separate public repository and owner-approved compatible license.
- BOINC Central preliminary approval before any volunteer jobs.

No authors have been contacted, no repository visibility or licensing changed, and no BOINC jobs have been submitted.
