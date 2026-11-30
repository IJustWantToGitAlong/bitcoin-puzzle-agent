# BOINC Central fit assessment — decision gate

**Assessment date:** 2026-11-30
**Decision:** The current finite-ring orbit workload is technically testable but is not yet a defensible BOINC Central science application. Do not submit it in its current form.

## Why the current workload does not yet fit

BOINC Central's published requirements say the computation must have a scientific or nonprofit goal, the software must be open source, conclusions must be public, and input/output data must be public and unencrypted. It also expects large numbers of independent jobs with runtimes from a few minutes to a day on typical volunteer computers.

The current worker computes a known orbit histogram for one fixed six-map action. The same expected histogram is encoded in the aggregator. Local width-11, width-12, and partitioned width-12 runs show that the implementation and job splitting work; they do not create a new scientific result or demonstrate a need for volunteer-scale throughput.

BOINC Central's own application catalog explicitly labels a repeat computation whose results are already known as having no scientific value when it is used only for application debugging. That is directly relevant to this prototype: scaling a known answer to a larger width is not, by itself, a sufficient research question.


## Additional mathematical review

A new note, `docs/FINITE-RING-ORBIT-COUNT-ANALYSIS.md`, derives the total orbit count for every modulus n using Burnside's lemma and fixed-point counts. In particular, for n=2^W it recovers the exact total number of orbits directly, without enumerating the residue space. This strengthens the no-go conclusion for the current stated objective: the total count is not a computationally open target. The note does not claim a full arbitrary-modulus orbit classification or identify a new research problem.

## What is already proven technically

- Worker and aggregator execute in local Podman containers.
- Full local width-11 and width-12 runs completed and matched the expected histograms.
- The width-12 space was also split into 16 independent jobs; the uploaded local log showed exact coverage with no gaps or overlaps and a successful aggregate check.
- The GitHub Actions workflow on the working branch completed successfully.

These are software-validation results only. They are not BOINC Central results and should not be described as scientific findings.

## Requirements that remain unmet

- **Nontrivial research question:** not established. The present task verifies a fixed, already-predicted result.
- **Need for volunteer scale:** not established. The local width-12 run completed quickly; no evidence currently shows that larger computation is scientifically necessary.
- **Open-source release:** unresolved. The repository is private and has no owner-approved license. The entire repository also contains unrelated Bitcoin/quantum research, so do not make the whole repository public merely to release this component.
- **Public research outputs:** no public data/result archive or research paper/report exists yet.
- **Independent validation design:** aggregator checks interval coverage and formula consistency, but the current protocol does not yet include independent redundant execution or an independently implemented verifier.

## A credible route to improve the research, without inventing novelty

1. Treat the existing orbit worker as a BOINC/BUDA packaging and reliability demonstration, not as the proposed science project.
2. Ask a computational algebra researcher or relevant mathematics forum to review whether there is a genuinely open problem in this area. Present the exact transformations, ring family, known formula, code, and completed widths; ask for a research question that is not already settled by the formula.
3. Only proceed if a specific open question emerges, such as a rigorously defined broader family of actions or rings for which the classification is not already known. State the conjecture, why existing theory does not settle it, and what computed outputs would constitute evidence. Do not assume such a question is novel or difficult until independently reviewed.
4. Build a small prototype for that question and estimate per-job runtimes. BOINC Central is intended for high-throughput workloads with many independent jobs; it is not a way to make a trivial calculation look scientifically significant.
5. Add independent result checking appropriate to the mathematical task. Volunteer hosts are untrusted and may return incorrect results; the project must be able to validate outputs rather than trust a single result.
6. Prepare a clean, separate public repository containing only the BOINC research application, its documentation, tests, and public inputs/outputs. Keep the main Bitcoin-puzzle repository private unless its owner separately decides otherwise.
7. Choose and add an open-source license only to that separate repository after checking that all included code is owned by the project owner and is compatible with the selected license.
8. Request BOINC Central's preliminary opinion before applying or submitting jobs.

## Public requirements checked

- BOINC Central researcher requirements: https://boinc.berkeley.edu/central/scientist.php
- BOINC Central application catalog, including the explicitly marked repeat/test-only application: https://boinc.berkeley.edu/central/show_apps.php
- BOINC Central overview and independent-researcher availability: https://boinc.berkeley.edu/central/

## Go / no-go rule

**No-go for submission today.** The current code may be retained as a local BUDA engineering test. Reconsider a BOINC Central application only after a specific, independently reviewed scientific question exists, the required computation genuinely benefits from distributed throughput, the output can be independently validated, and a clean public release is ready.

Do not submit jobs, claim scientific novelty, or imply BOINC Central approval before those conditions are met.
## Follow-up result: the orbit-size question is now solved for every modulus

`docs/GENERAL-MODULUS-ORBIT-CLASSIFICATION.md` derives the full orbit-size distribution for all positive moduli using stabilizer counts. The accompanying `scripts/buda_orbit_burnside.py` computes it in constant-size arithmetic, and GitHub Actions compares it with direct enumeration for moduli 1 through 30. The test workflow passed (run 46450950787).

This removes the most obvious proposed extension — moving from powers of two to arbitrary moduli — as a potential large-scale research workload. It is a useful exact result and software check, but not a reason to run BOINC. The current BOINC Central no-go decision therefore remains in force.

## Current BOINC Central research comparison

The official researcher page explicitly includes independent researchers, so institutional affiliation is not the blocker. The blocker is the scientific case and the open-source/public-data prerequisites. A comparison with current BOINC Central applications is recorded in `docs/BOINC-CENTRAL-RESEARCH-FIT-BENCHMARK.md`. In particular, the listed dimension-subgroups work is tied to a named open problem, a mathematical reduction, a large exact search, and a detailed replicated-job/result-collection design. We should use it as a quality benchmark, not copy or claim that project.
