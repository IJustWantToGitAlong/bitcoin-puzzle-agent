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
    if not qpu_workflows:
        raise RuntimeError("No IBM QPU workflows were checked")
    print(f"PASS: parsed {len(workflow_paths)} workflow YAML files; quota gates verified in {len(qpu_workflows)} IBM QPU workflows.")
    return qpu_workflows


if __name__ == "__main__":
    validate_workflows()
