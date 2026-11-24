import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from scripts.ibm_quantum_budget import (
    BudgetError,
    require_reservation,
    reserve_budget,
)


NOW = datetime(2026, 11, 23, 12, 0, tzinfo=timezone.utc)
START = "2026-11-05T00:00:00+00:00"
END = "2026-12-03T00:00:00+00:00"


def enabled_ledger():
    return {
        "schema_version": 1,
        "policy": {
            "enabled": True,
            "billing_cycle_start_utc": START,
            "billing_cycle_end_utc": END,
            "verified_at_utc": NOW.isoformat(),
            "verified_remaining_runtime_seconds": 600,
            "monthly_runtime_budget_seconds": 600,
            "runtime_reservation_seconds": 600,
            "verification_max_age_hours": 24,
            "max_jobs_per_cycle": 1,
            "max_total_shots_per_cycle": 256,
            "max_jobs_per_run": 1,
            "max_total_shots_per_run": 256,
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

    def test_disabled_by_default_blocks_reservation(self):
        data = enabled_ledger()
        data["policy"]["enabled"] = False
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "LOCKED"):
            reserve_budget(self.path, run_id="1", workflow="test", jobs=1, shots=128, now=NOW)

    def test_missing_cycle_dates_fail_closed(self):
        data = enabled_ledger()
        data["policy"]["billing_cycle_start_utc"] = None
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "billing_cycle_start_utc"):
            reserve_budget(self.path, run_id="1", workflow="test", jobs=1, shots=128, now=NOW)

    def test_stale_dashboard_verification_blocks(self):
        data = enabled_ledger()
        data["policy"]["verified_at_utc"] = (NOW - timedelta(hours=25)).isoformat()
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "stale"):
            reserve_budget(self.path, run_id="1", workflow="test", jobs=1, shots=128, now=NOW)

    def test_outside_billing_cycle_blocks(self):
        data = enabled_ledger()
        self.write(data)
        with self.assertRaisesRegex(BudgetError, "not active"):
            reserve_budget(
                self.path, run_id="1", workflow="test", jobs=1, shots=128,
                now=datetime(2026, 12, 4, tzinfo=timezone.utc),
            )

    def test_reservation_consumes_entire_verified_runtime_allowance(self):
        self.write(enabled_ledger())
        changed = reserve_budget(
            self.path, run_id="123", workflow="IBM small test",
            jobs=1, shots=128, now=NOW,
        )
        self.assertTrue(changed)
        data = self.read()
        self.assertEqual(data["policy"]["verified_remaining_runtime_seconds"], 0)
        self.assertEqual(data["reservations"][0]["reserved_runtime_seconds"], 600)
        self.assertEqual(data["reservations"][0]["status"], "reserved")

    def test_identical_reservation_is_idempotent(self):
        self.write(enabled_ledger())
        kwargs = dict(run_id="123", workflow="IBM small test", jobs=1, shots=128, now=NOW)
        self.assertTrue(reserve_budget(self.path, **kwargs))
        self.assertFalse(reserve_budget(self.path, **kwargs))
        self.assertEqual(len(self.read()["reservations"]), 1)

    def test_second_workflow_is_blocked_after_first_reservation(self):
        self.write(enabled_ledger())
        reserve_budget(
            self.path, run_id="123", workflow="IBM small test",
            jobs=1, shots=128, now=NOW,
        )
        with self.assertRaisesRegex(BudgetError, "Insufficient verified IBM runtime"):
            reserve_budget(
                self.path, run_id="124", workflow="IBM second test",
                jobs=1, shots=128, now=NOW,
            )

    def test_large_matrix_experiment_is_blocked(self):
        self.write(enabled_ledger())
        with self.assertRaisesRegex(BudgetError, "per-run safety cap"):
            reserve_budget(
                self.path, run_id="123", workflow="CHSH matrix",
                jobs=6, shots=24576, now=NOW,
            )

    def test_require_reservation_needs_matching_github_run(self):
        data = enabled_ledger()
        data["reservations"] = [{
            "run_id": "123",
            "workflow": "IBM small test",
            "run_attempt": 1,
            "jobs": 1,
            "shots": 128,
            "reserved_runtime_seconds": 600,
            "reserved_at_utc": NOW.isoformat(),
            "billing_cycle_start_utc": START,
            "billing_cycle_end_utc": END,
            "status": "reserved",
        }]
        self.write(data)
        env = {
            "GITHUB_ACTIONS": "true",
            "GITHUB_RUN_ID": "123",
            "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_WORKFLOW": "IBM small test",
        }
        self.assertEqual(require_reservation(self.path, env=env, now=NOW)["shots"], 128)
        env["GITHUB_RUN_ID"] = "999"
        with self.assertRaisesRegex(BudgetError, "No matching committed"):
            require_reservation(self.path, env=env, now=NOW)

    def test_workflow_rerun_attempt_is_blocked(self):
        self.write(enabled_ledger())
        with self.assertRaisesRegex(BudgetError, "reruns are blocked"):
            reserve_budget(
                self.path, run_id="123", workflow="IBM small test",
                jobs=1, shots=128, run_attempt=2, now=NOW,
            )

    def test_local_script_execution_is_blocked(self):
        self.write(enabled_ledger())
        with self.assertRaisesRegex(BudgetError, "guarded GitHub Actions"):
            require_reservation(
                self.path,
                env={"GITHUB_ACTIONS": "false", "GITHUB_RUN_ID": "1", "GITHUB_WORKFLOW": "test"},
                now=NOW,
            )


if __name__ == "__main__":
    unittest.main()
