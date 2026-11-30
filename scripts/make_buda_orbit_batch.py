"""Create a BUDA batch ZIP for finite-ring orbit verification."""
from __future__ import annotations
import argparse, json, zipfile
from pathlib import Path

def make_batch(output, widths, chunk_size):
    if chunk_size < 1:
        raise ValueError("chunk_size must be positive")
    if not widths or any(isinstance(w, bool) or not isinstance(w, int) or not 1 <= w <= 15 for w in widths):
        raise ValueError("widths must be a nonempty list of integers from 1 through 15")
    manifest = []
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for width in sorted(set(widths)):
            for start in range(0, 4**width, chunk_size):
                stop = min(start + chunk_size, 4**width)
                name = f"w{width:02d}_{start:012d}"
                task = {"schema_version": 1, "width": width, "start_index": start, "stop_index": stop}
                archive.writestr(f"{name}/task.json", json.dumps(task, sort_keys=True) + "\n")
                manifest.append({"job": name, **task})
    return {"archive": str(output), "job_count": len(manifest), "chunk_size": chunk_size, "jobs": manifest}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("buda-orbit-batch.zip"))
    parser.add_argument("--widths", type=int, nargs="+", default=[10,11,12])
    parser.add_argument("--chunk-size", type=int, default=1_048_576)
    args = parser.parse_args()
    print(json.dumps(make_batch(args.output, args.widths, args.chunk_size), indent=2))

if __name__ == "__main__":
    main()
