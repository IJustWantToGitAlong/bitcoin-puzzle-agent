import unittest

from scripts.workload_policy import GovernorConfig, evaluate


def healthy(**overrides):
    data = {
        "cpu_percent": 25,
        "available_memory_bytes": 8 * 1024**3,
        "total_memory_bytes": 16 * 1024**3,
        "on_battery": False,
        "telemetry_age_seconds": 1,
        "gpus": [{"index": 0, "temperature_c": 65,
                  "memory_free_mib": 8000, "memory_total_mib": 10000}],
    }
    data.update(overrides)
    return data


class WorkloadPolicyTests(unittest.TestCase):
    def test_healthy_host_and_gpu_are_allowed(self):
        result = evaluate(healthy())
        self.assertTrue(result["cpu_allowed"])
        self.assertTrue(result["gpu_allowed"]["0"]["allowed"])
        self.assertEqual(result["state"], "ready")

    def test_missing_or_stale_telemetry_fails_closed(self):
        missing = healthy()
        del missing["cpu_percent"]
        self.assertFalse(evaluate(missing)["cpu_allowed"])
        self.assertFalse(evaluate(healthy(telemetry_age_seconds=30))["cpu_allowed"])

    def test_battery_and_low_ram_pause_cpu(self):
        self.assertFalse(evaluate(healthy(on_battery=True))["cpu_allowed"])
        self.assertFalse(evaluate(healthy(available_memory_bytes=1024**3))["cpu_allowed"])

    def test_cpu_ceiling_pauses_cpu_and_gpu(self):
        result = evaluate(healthy(cpu_percent=85))
        self.assertFalse(result["cpu_allowed"])
        self.assertFalse(result["gpu_allowed"]["0"]["allowed"])

    def test_hot_or_memory_starved_gpu_is_individually_paused(self):
        data = healthy()
        data["gpus"] = [
            {"index": 0, "temperature_c": 81, "memory_free_mib": 9000, "memory_total_mib": 10000},
            {"index": 1, "temperature_c": 60, "memory_free_mib": 500, "memory_total_mib": 10000},
        ]
        result = evaluate(data)
        self.assertTrue(result["cpu_allowed"])
        self.assertFalse(result["gpu_allowed"]["0"]["allowed"])
        self.assertFalse(result["gpu_allowed"]["1"]["allowed"])

    def test_unknown_gpu_temperature_pauses_that_gpu_only(self):
        data = healthy()
        data["gpus"][0]["temperature_c"] = None
        result = evaluate(data)
        self.assertTrue(result["cpu_allowed"])
        self.assertFalse(result["gpu_allowed"]["0"]["allowed"])

    def test_thresholds_are_configurable_downward(self):
        config = GovernorConfig(max_cpu_percent=30)
        self.assertFalse(evaluate(healthy(cpu_percent=30), config)["cpu_allowed"])


if __name__ == "__main__":
    unittest.main()
