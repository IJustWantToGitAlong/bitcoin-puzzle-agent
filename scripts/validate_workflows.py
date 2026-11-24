"""Validate workflow YAML and the fail-closed IBM rolling-window QPU gates."""
import json
from pathlib import Path

import yaml


class UniqueKeyLoader(yaml.BaseLoader):
    def construct_mapping(self, node, deep=False):
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in mapping:
                raise ValueError(f"Duplicate YAML key: {key!r}")
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


def _validate_budget_policy(repo_root: Path) -> None:
    path = repo_root / "reports" / "ibm_quantum_budget.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    policy = data.get("policy", {})
    expected = {
        "quota_window_days": 28,
        "rolling_window_runtime_cap_seconds": 600,
        "runtime_reservation_seconds": 600,
        "verification_max_age_hours": 24,
        "max_workflow_runs_per_window": 1,
        "max_jobs_per_window": 5,
        "max_total_shots_per_window": 107520,
        "max_jobs_per_run": 5,
        "max_total_shots_per_run": 107520,
        "allowed_workflow": "IBM Quantum Bell-State Tomography",
        "allowed_backend": "ibm_kingston",
        "allowed_jobs_per_run": 5,
        "allowed_total_shots_per_run": 107520,
    }
    for key, value in expected.items():
        if policy.get(key) != value:
            raise ValueError(f"{path}: {key} must be {value!r}")
    if not isinstance(policy.get("enabled"), bool):
        raise ValueError(f"{path}: enabled must be a boolean")
    remaining = policy.get("verified_remaining_runtime_seconds")
    if isinstance(remaining, bool) or not isinstance(remaining, int) or not 0 <= remaining <= 600:
        raise ValueError(f"{path}: verified remaining runtime must be an integer from 0 to 600")


def _validate_tomography_workflow(root: Path) -> None:
    path = root / "ibm-quantum-bell-tomography.yml"
    data = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    dispatch_inputs = data.get("on", {}).get("workflow_dispatch", {}).get("inputs", {})
    if set(dispatch_inputs) != {"confirm_free_quota"}:
        raise ValueError(f"{path}: only the required quota-confirmation input is permitted")
    jobs = data.get("jobs", {})
    hardware = jobs.get("hardware")
    if not hardware or "confirm_free_quota" not in str(hardware.get("if", "")):
        raise ValueError(f"{path}: hardware job must require confirm_free_quota")

    steps = hardware.get("steps", [])
    reserve_steps = [s for s in steps if "ibm_quantum_budget.py reserve" in str(s.get("run", ""))]
    if len(reserve_steps) != 1:
        raise ValueError(f"{path}: exactly one budget reservation step is required")
    reserve_run = str(reserve_steps[0].get("run", ""))
    for token in ("--backend ibm_kingston", "--jobs 5", "--shots 107520"):
        if token not in reserve_run:
            raise ValueError(f"{path}: reservation must include {token}")

    tomography_steps = [s for s in steps if "python scripts/ibm_quantum_bell_tomography.py" in str(s.get("run", ""))]
    if len(tomography_steps) != 1:
        raise ValueError(f"{path}: exactly one tomography execution step is required")
    env = tomography_steps[0].get("env", {})
    expected_env = {
        "IQP_BACKEND": "ibm_kingston",
        "IQP_SHOTS": "1024",
        "IQP_REPEATS": "5",
    }
    for key, value in expected_env.items():
        if env.get(key) != value:
            raise ValueError(f"{path}: {key} must be fixed at {value}")

    bootstrap_steps = [s for s in steps if "bell_tomography_bootstrap.py" in str(s.get("run", ""))]
    if len(bootstrap_steps) != 1 or "--samples 400" not in str(bootstrap_steps[0].get("run", "")):
        raise ValueError(f"{path}: exactly 400 bootstrap samples are required")


def validate_workflows(root=Path(".github/workflows")):
    workflow_paths = sorted(root.glob("*.yml"))
    if not workflow_paths:
        raise RuntimeError(f"No workflows found under {root}")
    repo_root = root.parent.parent
    _validate_budget_policy(repo_root)
    qpu_workflows = []
    for path in workflow_paths:
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
        if not isinstance(data, dict):
            raise ValueError(f"{path}: top-level YAML must be a mapping")
        if path.name.startswith("ibm-quantum-") and path.name not in {"ibm-quantum-check.yml"}:
            qpu_workflows.append(path)
            dispatch = data.get("on", {}).get("workflow_dispatch", {})
            inputs = dispatch.get("inputs", {})
            confirm = inputs.get("confirm_free_quota")
            if not confirm or confirm.get("type") != "boolean" or confirm.get("default") != "false":
                raise ValueError(f"{path}: missing required default-false confirm_free_quota boolean")
            if confirm.get("required") != "true":
                raise ValueError(f"{path}: confirm_free_quota must be required")
            jobs = data.get("jobs", {})
            gated = [job for job in jobs.values() if "confirm_free_quota" in str(job.get("if", ""))]
            if not gated:
                raise ValueError(f"{path}: no job condition checks confirm_free_quota")
            if "schedule" in data.get("on", {}):
                raise ValueError(f"{path}: hardware workflow must not have a schedule trigger")
            if data.get("permissions", {}).get("contents") != "write":
                raise ValueError(f"{path}: budget reservation requires contents: write")
            concurrency = data.get("concurrency", {})
            if concurrency.get("group") != "ibm-qpu-28-day-window" or concurrency.get("cancel-in-progress") != "false":
                raise ValueError(f"{path}: missing shared non-cancelling 28-day QPU concurrency group")
            guarded_steps = [
                step
                for job in jobs.values()
                for step in job.get("steps", [])
                if "ibm_quantum_budget.py reserve" in str(step.get("run", ""))
            ]
            if not guarded_steps:
                raise ValueError(f"{path}: no shared IBM QPU budget reservation step found")
            if any("matrix" in job.get("strategy", {}) for job in jobs.values()):
                if not any(job.get("strategy", {}).get("max-parallel") == "1" for job in jobs.values()):
                    raise ValueError(f"{path}: matrix QPU submissions must be serialized")
    if not qpu_workflows:
        raise RuntimeError("No IBM QPU workflows were checked")
    _validate_tomography_workflow(root)
    script_root = root.parent.parent / "scripts"
    guarded_scripts = sorted(
        path for path in script_root.glob("ibm_quantum_*.py")
        if path.name not in {"ibm_quantum_check.py", "ibm_quantum_budget.py"}
    )
    for script_path in guarded_scripts:
        if "require_reservation()" not in script_path.read_text(encoding="utf-8"):
            raise ValueError(f"{script_path}: hardware script is missing its in-process budget reservation check")
    if not guarded_scripts:
        raise RuntimeError("No IBM hardware scripts were checked")
    print(
        f"PASS: parsed {len(workflow_paths)} workflow YAML files; "
        f"quota gates verified in {len(qpu_workflows)} IBM QPU workflows and "
        f"{len(guarded_scripts)} hardware scripts; exact 5×21×1,024 tomography workload locked."
    )
    return qpu_workflows


if __name__ == "__main__":
    validate_workflows()
