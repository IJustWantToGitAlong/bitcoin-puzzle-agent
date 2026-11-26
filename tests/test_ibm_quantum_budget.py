import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from scripts.ibm_quantum_budget import (
    ALLOWED_BACKEND,
    ALLOWED_JOBS,
    ALLOWED_SHOTS,
    ALLOWED_WORKFLOW,
    BudgetError,
    require_reservation,
    reserve_budget,
)

NOW = datetime(2026, 11, 24, 18, 0, tzinfo=timezone.utc)


def enabled_ledger():
    return {
        "schema_version": 2,
        "policy": {
            "enabled": True,
            "quota_window_days": 28,
            "rolling_window_runtime_cap_seconds": 600,
            "runtime_reservation_seconds": 600,
            "verification_max_age_hours": 24,
            "verified_at_utc": NOW.isoformat(),
            "verified_remaining_runtime_seconds": 600,
            "max_workflow_runs_per_window": 1,
            "max_jobs_per_window": ALLOWED_JOBS,
            "max_total_shots_per_window": ALLOWED_SHOTS,
            "max_jobs_per_run": ALLOWED_JOBS,
            "max_total_shots_per_run": ALLOWED_SHOTS,
            "allowed_workflow": ALLOWED_WORKFLOW,
            "allowed_backend": ALLOWED_BACKEND,
            "allowed_jobs_per_run": ALLOWED_JOBS,
            "allowed_total_shots_per_run": ALLOWED_SHOTS,
        },
        "reservations": [],
    }


class IBMQuantumBudgetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "ibm_quantum_budget.json"

    def tearDown(self):
        self.temp.cleanup()

    def write(self, data):
        self.path.write_text(json.dumps(data), encoding="utf-8")

    def read(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def reserve_kwargs(self, **overrides):
        args = dict(
            run_id="123", workflow=ALLOWED_WORKFLOW, backend=ALLOWED_BACKEND,
            jobs=ALLOWED_JOBS, shots=ALLOWED_SHOTS, now=NOW,
        )
        args.update(overrides)
        return args

    def test_disabled_by_default_blocks_reservation(self):
        data = enabled_ledger()
        data["policy"]["enabled"] = False
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "LOCKED"):
            reserve_budget(self.path, **self.reserve_kwargs())

    def test_stale_dashboard_verification_blocks(self):
        data = enabled_ledger()
        data["policy"]["verified_at_utc"] = (NOW - timedelta(hours=25)).isoformat()
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "stale"):
            reserve_budget(self.path, **self.reserve_kwargs())

    def test_future_dashboard_verification_blocks(self):
        data = enabled_ledger()
        data["policy"]["verified_at_utc"] = (NOW + timedelta(hours=1)).isoformat()
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "future-dated"):
            reserve_budget(self.path, **self.reserve_kwargs())

    def test_insufficient_remaining_runtime_blocks(self):
        data = enabled_ledger()
        data["policy"]["verified_remaining_runtime_seconds"] = 599
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "Insufficient verified IBM runtime"):
            reserve_budget(self.path, **self.reserve_kwargs())

    def test_only_allowlisted_workflow_is_permitted(self):
        self.write(enabled_ledger())
        with self.assertRaisesRegex(BudgetError, "not allowlisted"):
            reserve_budget(self.path, **self.reserve_kwargs(workflow="IBM Quantum CHSH Validation"))

    def test_only_allowlisted_backend_is_permitted(self):
        self.write(enabled_ledger())
        with self.assertRaisesRegex(BudgetError, "only ibm_kingston"):
            reserve_budget(self.path, **self.reserve_kwargs(backend="ibm_fez"))

    def test_only_exact_5_by_1024_tomography_workload_is_permitted(self):
        self.write(enabled_ledger())
        with self.assertRaisesRegex(BudgetError, "only authorized workload"):
            reserve_budget(self.path, **self.reserve_kwargs(jobs=10, shots=430080))

    def test_reservation_consumes_entire_verified_runtime_allowance(self):
        self.write(enabled_ledger())
        changed = reserve_budget(self.path, **self.reserve_kwargs())
        self.assertTrue(changed)
        data = self.read()
        self.assertEqual(data["policy"]["verified_remaining_runtime_seconds"], 0)
        self.assertEqual(data["reservations"][0]["reserved_runtime_seconds"], 600)
        self.assertEqual(data["reservations"][0]["backend"], ALLOWED_BACKEND)
        self.assertEqual(data["reservations"][0]["jobs"], 5)
        self.assertEqual(data["reservations"][0]["shots"], 107520)

    def test_temporary_test_ledger_does_not_export_fake_github_authorization(self):
        self.write(enabled_ledger())
        env_file = Path(self.temp.name) / "github_env"
        with patch.dict(os.environ, {"GITHUB_ENV": str(env_file), "GITHUB_ACTIONS": "true"}):
            reserve_budget(self.path, **self.reserve_kwargs())
        self.assertFalse(env_file.exists())

    def test_real_default_ledger_exports_authorization_only_in_actions(self):
        self.write(enabled_ledger())
        env_file = Path(self.temp.name) / "github_env"
        with patch("scripts.ibm_quantum_budget.DEFAULT_LEDGER", self.path):
            with patch.dict(os.environ, {"GITHUB_ENV": str(env_file), "GITHUB_ACTIONS": "true"}):
                reserve_budget(self.path, **self.reserve_kwargs())
        exported = env_file.read_text(encoding="utf-8")
        self.assertIn("IQP_BUDGET_RESERVED=1", exported)
        self.assertIn("IQP_BUDGET_RESERVATION_RUN_ID=123", exported)

    def test_identical_reservation_is_idempotent(self):
        self.write(enabled_ledger())
        kwargs = self.reserve_kwargs()
        self.assertTrue(reserve_budget(self.path, **kwargs))
        self.assertFalse(reserve_budget(self.path, **kwargs))
        self.assertEqual(len(self.read()["reservations"]), 1)

    def test_second_run_is_blocked_within_rolling_28_day_window(self):
        self.write(enabled_ledger())
        reserve_budget(self.path, **self.reserve_kwargs())
        data = self.read()
        data["policy"]["verified_remaining_runtime_seconds"] = 600
        data["policy"]["verified_at_utc"] = NOW.isoformat()
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "workflow cap reached"):
            reserve_budget(self.path, **self.reserve_kwargs(run_id="124"))

    def test_reservation_ages_out_only_after_28_days_and_requires_fresh_quota_check(self):
        self.write(enabled_ledger())
        reserve_budget(self.path, **self.reserve_kwargs())
        data = self.read()
        later = NOW + timedelta(days=29)
        data["policy"]["verified_remaining_runtime_seconds"] = 600
        data["policy"]["verified_at_utc"] = later.isoformat()
        self.write(data)
        changed = reserve_budget(self.path, **self.reserve_kwargs(run_id="124", now=later))
        self.assertTrue(changed)

    def test_require_reservation_needs_matching_run_and_backend(self):
        data = enabled_ledger()
        data["reservations"] = [{
            "run_id": "123", "workflow": ALLOWED_WORKFLOW, "backend": ALLOWED_BACKEND,
            "run_attempt": 1, "jobs": ALLOWED_JOBS, "shots": ALLOWED_SHOTS,
            "reserved_runtime_seconds": 600, "reserved_at_utc": NOW.isoformat(),
            "status": "reserved",
        }]
        data["policy"]["verified_remaining_runtime_seconds"] = 0
        self.write(data)
        env = {
            "GITHUB_ACTIONS": "true", "GITHUB_RUN_ID": "123",
            "GITHUB_RUN_ATTEMPT": "1", "GITHUB_WORKFLOW": ALLOWED_WORKFLOW,
            "IQP_BACKEND": ALLOWED_BACKEND,
        }
        self.assertEqual(require_reservation(self.path, env=env, now=NOW)["shots"], ALLOWED_SHOTS)
        env["GITHUB_RUN_ID"] = "999"
        with self.assertRaisesRegex(BudgetError, "No matching committed"):
            require_reservation(self.path, env=env, now=NOW)
        env["GITHUB_RUN_ID"] = "123"
        env["IQP_BACKEND"] = "ibm_fez"
        with self.assertRaisesRegex(BudgetError, "not allowlisted"):
            require_reservation(self.path, env=env, now=NOW)

    def test_workflow_rerun_attempt_is_blocked(self):
        self.write(enabled_ledger())
        with self.assertRaisesRegex(BudgetError, "reruns are blocked"):
            reserve_budget(self.path, **self.reserve_kwargs(run_attempt=2))

    def test_local_script_execution_is_blocked(self):
        self.write(enabled_ledger())
        with self.assertRaisesRegex(BudgetError, "guarded GitHub Actions"):
            require_reservation(
                self.path,
                env={
                    "GITHUB_ACTIONS": "false", "GITHUB_RUN_ID": "1",
                    "GITHUB_WORKFLOW": ALLOWED_WORKFLOW, "IQP_BACKEND": ALLOWED_BACKEND,
                },
                now=NOW,
            )

    def test_non_28_day_policy_cannot_be_enabled(self):
        data = enabled_ledger()
        data["policy"]["quota_window_days"] = 30
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "quota_window_days"):
            reserve_budget(self.path, **self.reserve_kwargs())


if __name__ == "__main__":
    unittest.main()
