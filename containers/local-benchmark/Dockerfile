# Local reproducibility container only; not yet a BOINC Central BUDA app.
FROM python:3.12-slim

WORKDIR /app
RUN python -m pip install --no-cache-dir --disable-pip-version-check "coincurve==21.0.0"
COPY scripts/puzzle71_benchmark.py /app/puzzle71_benchmark.py

# Short, conservative fixed-public-vector benchmark.
# It repeats scalar=1 only; it never enumerates Puzzle #71 candidates.
CMD ["python", "/app/puzzle71_benchmark.py", "--seconds", "10", "--max-workers", "2", "--output", "/tmp/puzzle71_benchmark.json"]
