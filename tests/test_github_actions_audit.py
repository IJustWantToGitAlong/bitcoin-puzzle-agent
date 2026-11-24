import unittest

from scripts.github_actions_audit import build_audit


class GitHubActionsAuditTests(unittest.TestCase):
    def fake_api(self, endpoints):
        def get(endpoint):
            if endpoint not in endpoints:
                raise AssertionError(f"unexpected endpoint: {endpoint}")
            return endpoints[endpoint]
        return get

    def test_collects_recent_runs_active_jobs_failures_and_artifacts(self):
        endpoints = {
            "repos/example/repo/actions/runs?per_page=2": {
                "workflow_runs": [
                    {"id": 101, "run_number": 7, "name": "Daily Research", "status": "in_progress", "conclusion": None, "html_url": "https://example/run/101"},
                    {"id": 100, "run_number": 6, "name": "Offline Tests", "status": "completed", "conclusion": "failure", "html_url": "https://example/run/100"},
                ]
            },
            "repos/example/repo/actions/runs/101/jobs?per_page=100": {
                "jobs": [
                    {"id": 201, "name": "research", "status": "in_progress", "conclusion": None, "steps": [{"name": "Run tests", "status": "in_progress", "conclusion": None}]}
                ]
            },
            "repos/example/repo/actions/runs/101/artifacts?per_page=100": {
                "artifacts": [{"id": 301, "name": "research-report", "size_in_bytes": 1234, "expired": False}]
            },
            "repos/example/repo/actions/runs/100/jobs?per_page=100": {
                "jobs": [{"id": 200, "name": "offline", "status": "completed", "conclusion": "failure", "steps": [{"name": "test", "status": "completed", "conclusion": "failure"}]}]
            },
            "repos/example/repo/actions/runs/100/artifacts?per_page=100": {
                "artifacts": [{"id": 300, "name": "failed-test-log", "size_in_bytes": 100, "expired": True}]
            },
        }
        report = build_audit(self.fake_api(endpoints), "example/repo", 2)
        self.assertEqual(report["runs_returned"], 2)
        self.assertEqual(len(report["active_jobs"]), 1)
        self.assertEqual(report["active_jobs"][0]["job_id"], 201)
        self.assertEqual(len(report["failed_jobs"]), 1)
        self.assertEqual(report["failed_jobs"][0]["run_id"], 100)
        self.assertEqual(len(report["artifacts"]), 2)
        self.assertTrue(report["artifacts"][1]["expired"])
        self.assertEqual(report["api_errors"], [])

    def test_keeps_run_when_job_endpoint_fails(self):
        def get(endpoint):
            if endpoint == "repos/example/repo/actions/runs?per_page=1":
                return {"workflow_runs": [{"id": 9, "name": "x"}]}
            if endpoint.endswith("/runs/9/jobs?per_page=100"):
                raise RuntimeError("permission denied")
            if endpoint.endswith("/runs/9/artifacts?per_page=100"):
                return {"artifacts": []}
            raise AssertionError(endpoint)
        report = build_audit(get, "example/repo", 1)
        self.assertEqual(report["runs_returned"], 1)
        self.assertEqual(len(report["api_errors"]), 1)
        self.assertIn("permission denied", report["runs"][0]["jobs_error"])

    def test_rejects_invalid_repository_and_limit(self):
        with self.assertRaises(ValueError):
            build_audit(lambda _: {}, "bad", 1)
        with self.assertRaises(ValueError):
            build_audit(lambda _: {}, "example/repo", 0)


if __name__ == "__main__":
    unittest.main()
