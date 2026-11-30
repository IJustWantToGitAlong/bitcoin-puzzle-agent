# BOINC Central application draft — finite-ring orbit verification

**Status:** HOLD — not suitable for submission in its current form. This is retained as a planning draft only. No BOINC jobs have been created or dispatched. See `docs/BOINC-CENTRAL-FIT-ASSESSMENT.md` for the current no-go assessment.

## Proposed project

**Working title:** Reproducible finite-ring orbit classification at scale

**Researcher:** Independent researcher (no university or laboratory affiliation is claimed).

**Research area:** Computational mathematics / computational algebra.

## Short project description

This project develops a reproducible computational check of the orbit structure induced by the six Eisenstein-unit transformations on the finite set (Z/2^W Z)^2. For each width W, the worker enumerates residue pairs, computes each six-element orbit, and counts one canonical representative per orbit. The proposed closed-form histogram is one orbit of size 1, one orbit of size 3, and (4^W-4)/6 orbits of size 6.

The purpose is computational verification and independent reproducibility of this finite-ring classification, not discovery of a new theorem. This purpose alone is currently too weak to justify volunteer computing: the predicted result is already known and the implementation has verified widths through 12 locally. This draft must not be submitted unless a separate, independently reviewed, nontrivial research question is established.

## Scientific question and honest scope

Can independent, separately executed interval jobs reproduce the predicted orbit classification over larger finite rings, with complete coverage and independently checkable outputs?

The current code tests the specific six-map action described in docs/buda-orbit-research.md. It does not currently explore a broader family of group actions, prove the formula, or establish a new mathematical result. The width-11, width-12, and 16-way partitioned width-12 runs are local engineering/correctness tests only. They demonstrate that the worker and aggregator operate correctly on the tested cases; they do not establish that volunteer-scale computation is scientifically necessary.

**Important eligibility risk:** Because the predicted histogram is already known and local runs have verified widths through 12, BOINC Central may reasonably conclude that the present computation does not justify volunteer resources. We should ask BOINC Central for a preliminary suitability assessment before requesting compute. Do not exaggerate novelty, urgency, or scientific impact.

## Method

1. Flatten each residue pair to an integer index in [0,4^W).
2. Assign each job a width and a half-open index interval [start, stop).
3. Map each index to a residue pair modulo 2^W.
4. Compute its orbit under the six transformations and count it only if it is the lexicographically smallest orbit member.
5. Emit a JSON result containing the interval, task-input SHA-256, histogram, processed count, and safety metadata.
6. Aggregate results only if intervals cover the complete index range exactly once, all per-job metadata and counts are internally consistent, and the combined histogram matches the stated prediction.

## Existing validation evidence

The following results were supplied from local Windows/Podman executions on 2026-11-30:

| Run | Work completed | Outcome |
|---|---:|---|
| Full width 11 | 4,194,304 residue pairs | Passed; histogram 1 / 1 / 699,050 |
| Full width 12 | 16,777,216 residue pairs | Passed; histogram 1 / 1 / 2,796,202 |
| Partitioned width 12 | 16 independent jobs; 16,777,216 total residue pairs | Passed; exact coverage, no gaps or overlaps, aggregate checks passed |

GitHub Actions validation on the working branch also passed (workflow run 46447372109). These are development tests, not BOINC volunteer-compute results.

## Proposed volunteer-computing plan — currently on hold

- Begin with a small, explicitly approved pilot only.
- Use disjoint, deterministic input intervals; no adaptive or unbounded job generation.
- Keep each job within BOINC Central's stated typical-host limits and target a runtime of a few minutes, subject to measured benchmarks.
- Publish all inputs, source, output schema, and validation logic in an openly accessible location.
- Validate aggregate coverage and result consistency before reporting any scientific conclusion.
- Stop the pilot if the results merely repeat already-known behavior without a defensible research benefit.

No final width range, chunk size, total job count, CPU-hour request, or GPU request is asserted here. Those must be derived from measured per-job runtimes and BOINC Central's guidance, not guessed.

## Data, privacy, security, and cost

- Inputs are public mathematical parameters only.
- No personal or sensitive data is needed.
- No Bitcoin private keys, candidate private-key ranges, wallet data, transaction signing, or secret material are part of this workload.
- The worker uses Python's standard library.
- The proposed container is CPU-only; no GPU acceleration is currently implemented.
- The local development and test workflow uses free Podman and local hardware.
- No paid cloud, QPU, or hosted compute is requested.
- BOINC Central hosting is not being requested at this stage. First establish a genuine scientific question and demonstrate why volunteer-scale throughput is needed.

## Open-source and public-release prerequisites — unresolved

BOINC Central requires open-source software and publicly available, unencrypted input/output data. At the time this draft was prepared:

- The GitHub repository is private.
- A LICENSE file was not found on the working branch.
- The owner has not selected or approved an open-source license.
- Therefore the open-source/public-access requirement is not yet satisfied.

Before applying, the owner must choose an appropriate open-source license and explicitly approve making the relevant source, documentation, and reproducibility data publicly available. Do not publish this private repository or select a license on the owner's behalf.

## Questions for BOINC Central before a formal application

1. Is a finite-ring computational verification project with an already stated closed-form prediction, and local validation through width 12, within BOINC Central's scientific scope?
2. Would a bounded higher-width reproducibility pilot be considered worthwhile, or is the current task too small/trivial for volunteer computing?
3. What minimum job duration, batch scale, and resource limits would you recommend for a CPU-only BUDA application?
4. What public-source and licensing arrangements do you require before a project application can be considered?
5. Is an independent researcher without institutional affiliation eligible to submit this type of project?

## Suggested preliminary inquiry (ask for advice only; do not apply)

Subject: Preliminary suitability question — independent computational mathematics / BUDA

Hello BOINC Central team,

I am an independent researcher preparing a small, open computational-mathematics project and would appreciate a suitability check before submitting a formal application or requesting volunteer resources.

The proposed workload verifies the orbit classification of a specific six-transformation action on finite rings. It partitions the finite residue space into independent interval jobs, computes canonical orbit representatives, and validates complete coverage and aggregate histograms. The worker and aggregator are implemented in Python and packaged for local Podman testing.

I want to be transparent that the predicted orbit-count formula is already known. Local tests have completed the full width-11 and width-12 spaces, including a 16-job partitioned width-12 run. I am not claiming a new theorem; the question is whether a carefully bounded higher-width reproducibility study would provide enough scientific value to justify volunteer computing. If not, I would rather learn that before consuming volunteer resources.

The current source repository is private and does not yet contain an owner-approved open-source license. I will not submit jobs or represent the code as open source until those prerequisites are resolved.

Could you advise whether this project is potentially within BOINC Central's scope, and what additional scientific justification or technical requirements you would expect?

Thank you,
[Researcher's preferred name]

---

## Submission checklist

- [ ] Obtain preliminary feedback from BOINC Central on scientific suitability.
- [ ] Owner chooses and approves an open-source license.
- [ ] Owner approves public release of the relevant code and data.
- [ ] Confirm repository visibility/public mirror plan.
- [ ] Measure realistic per-job runtimes at candidate widths and chunk sizes.
- [ ] Define a bounded pilot with explicit total job and resource caps.
- [ ] Confirm BUDA app/variant configuration with current BOINC Central instructions.
- [ ] Submit the formal application only after the owner reviews and approves it.
- [ ] Do not upload or submit any volunteer jobs until BOINC Central has granted access and the owner explicitly approves the pilot.

## Current decision

Do not submit this draft. BOINC Central's application catalog explicitly distinguishes repeat jobs with already-known results as having no scientific value when used only for application debugging. The present orbit workload is closest to that category. Use the code as an engineering proof-of-concept while seeking independent mathematical review of a genuinely open extension. See `docs/BOINC-CENTRAL-FIT-ASSESSMENT.md`.
