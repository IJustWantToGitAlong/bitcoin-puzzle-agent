"""Validate workflow YAML and safety gates on IBM QPU workflows."""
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


def validate_workflows(root=Path(".github/workflows")):
    workflow_paths = sorted(root.glob("*.yml"))
    if not workflow_paths:
        raise RuntimeError(f"No workflows found under {root}")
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
            if concurrency.get("group") != "ibm-qpu-monthly-budget" or concurrency.get("cancel-in-progress") != "false":
                raise ValueError(f"{path}: missing shared non-cancelling QPU concurrency group")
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
        f"{len(guarded_scripts)} hardware scripts."
    )
    return qpu_workflows


if __name__ == "__main__":
    validate_workflows()
