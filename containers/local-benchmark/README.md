# Local Podman benchmark container

This is a **local smoke-test and reproducibility package**, not a BOINC Central submission and not a Puzzle #71 key-search program.

It runs the repository's existing `scripts/puzzle71_benchmark.py`, which repeatedly checks the fixed public secp256k1 test vector for scalar 1 and verifies its known HASH160. It does not enumerate candidate scalars, search the Puzzle #71 interval, create/store private keys, access wallets, or sign transactions.

## Build (from the repository root)

With Podman Desktop / Podman running:

```powershell
podman build -f containers/local-benchmark/Dockerfile -t puzzle71-public-benchmark .
```

## Run

```powershell
podman run --rm --security-opt=no-new-privileges puzzle71-public-benchmark
```

The container prints a JSON report. The default run is 10 seconds and uses at most two worker processes. The report's interval-time projection is a mathematical extrapolation from this fixed-vector microbenchmark, **not evidence that the interval was searched**.

## Why this is not yet a BOINC Central app

BOINC Central uses its BUDA interface for Docker/Podman-packaged applications, but acceptance is a separate step. Its published requirements include a scientific or non-profit goal, open-source software, public unencrypted input/output, and independent jobs that are useful on volunteer computers. This container is only a local packaging test; it does not yet implement BUDA's input/output contract or job-batch interface.

Before any volunteer jobs are submitted, the research proposal and the exact useful scientific workload must be reviewed for eligibility. Do not distribute empty/repetitive work merely to consume volunteer CPU time. No cloud services, QPU access, paid API, or paid hosting are used by this local test.
