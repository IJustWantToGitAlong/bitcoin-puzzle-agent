"""Aggregate per-backend CHSH validation JSON artifacts into a summary."""
import glob
import json
import math
import os
import statistics
from datetime import datetime, timezone

# Two-sided 95% Student-t critical values for df 1..30.
T95 = {1:12.706,2:4.303,3:3.182,4:2.776,5:2.571,6:2.447,7:2.365,8:2.306,9:2.262,
       10:2.228,11:2.201,12:2.179,13:2.160,14:2.145,15:2.131,16:2.120,17:2.110,
       18:2.101,19:2.093,20:2.086,21:2.080,22:2.074,23:2.069,24:2.064,25:2.060,
       26:2.056,27:2.052,28:2.048,29:2.045,30:2.042}

reports = []
for path in sorted(glob.glob("chsh_validation_*.json")):
    with open(path, encoding="utf-8") as f:
        reports.append(json.load(f))
if len(reports) != 3:
    raise SystemExit(f"Expected 3 backend JSON reports, found {len(reports)}.")

rows = []
for report in reports:
    values = [float(run["raw_chsh_s"]) for run in report["runs"]]
    n = len(values)
    if n < 2:
        raise SystemExit(f"Need at least 2 independent repetitions for {report['backend']}.")
    mean = statistics.mean(values)
    sd = statistics.stdev(values)
    se_between = sd / math.sqrt(n)
    critical = T95.get(n - 1, 1.96)
    ci = [mean - critical * se_between, mean + critical * se_between]
    corrected = [float(run["readout_mitigated_chsh_s"]) for run in report["runs"]]
    shot_se = [float(run["raw_shot_standard_error"]) for run in report["runs"]]
    rows.append({
        "backend": report["backend"], "repetitions": n, "shots_per_circuit": report["shots_per_circuit"],
        "raw_s_values": values, "mean_raw_s": mean, "between_run_sd": sd,
        "between_run_se": se_between, "raw_mean_95pct_t_ci": ci,
        "mean_within_run_shot_se": statistics.mean(shot_se),
        "mean_mitigated_s_diagnostic": statistics.mean(corrected),
        "all_repetitions_above_2": all(v > 2 for v in values),
        "total_chsh_shots": sum(r["chsh_shots"] for r in report["runs"]),
        "total_calibration_shots": sum(sum(r["calibration_shots"]) for r in report["runs"]),
        "job_ids": [r["job_id"] for r in report["runs"]],
    })

rows.sort(key=lambda r: r["mean_raw_s"], reverse=True)
summary = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "interpretation": "Exploratory hardware CHSH replication; not a loophole-free Bell test.",
    "classical_bound_abs_s": 2.0, "ideal_quantum_value": 2 * math.sqrt(2),
    "backends_ranked_by_mean_raw_s": rows,
    "total_hardware_shots": sum(r["total_chsh_shots"] + r["total_calibration_shots"] for r in rows),
}
with open("chsh_validation_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

lines = [
    "# IBM Quantum CHSH validation summary", "",
    f"Generated: {summary['created_utc']}", "",
    "**Interpretation:** exploratory hardware CHSH replication, not a loophole-free Bell test.", "",
    "| Backend | Reps | Mean raw S | Between-run SD | 95% t CI for mean | Mean shot SE | All reps > 2? |",
    "|---|---:|---:|---:|---:|---:|:---:|",
]
for r in rows:
    lines.append(f"| {r['backend']} | {r['repetitions']} | {r['mean_raw_s']:.4f} | {r['between_run_sd']:.4f} | [{r['raw_mean_95pct_t_ci'][0]:.4f}, {r['raw_mean_95pct_t_ci'][1]:.4f}] | {r['mean_within_run_shot_se']:.4f} | {'Yes' if r['all_repetitions_above_2'] else 'No'} |")
lines += [
    "", "## Reading the statistics", "",
    "- The confidence interval uses the **independent repetition means** (Student-t, two-sided 95%); it captures run-to-run variation, not just shot noise.",
    "- Mean within-run shot SE is shown separately and is not substituted for the between-run confidence interval.",
    "- Readout-mitigated means are diagnostic only. Linear inversion can amplify noise and can exceed the ideal quantum value; raw S is the primary comparison.",
    "- A confidence interval above +2 is evidence of a positive CHSH violation for this experimental implementation, subject to the assumptions and limitations below.",
    "- This experiment does not close locality, detection, or freedom-of-choice loopholes; settings are preselected circuits on a cloud processor, not spacelike-separated independent trials.",
    "",
    f"**Total hardware shots submitted:** {summary['total_hardware_shots']:,} (CHSH plus calibration).",
    "",
    "## Per-backend repeat values", "",
]
for r in rows:
    lines.append(f"- **{r['backend']} raw S:** " + ", ".join(f"{v:.4f}" for v in r["raw_s_values"]))
    lines.append(f"  - Readout-mitigated mean (diagnostic): {r['mean_mitigated_s_diagnostic']:.4f}")
    lines.append(f"  - IBM job IDs: " + ", ".join(r["job_ids"]))
with open("chsh_validation_summary.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
