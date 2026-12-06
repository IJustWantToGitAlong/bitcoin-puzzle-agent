import unittest

from scripts.workload_governor import HysteresisGovernor


def healthy(**overrides):
    data = {
        "cpu_percent": 20,
        "available_memory_bytes": 8 * 1024**3,
        "total_memory_bytes": 16 * 1024**3,
        "on_battery": False,
        "telemetry_age_seconds": 1,
        "gpus": [{"index": 0, "temperature_c": 65,
                  "memory_free_mib": 8000, "memory_total_mib": 10000}],
    }
    data.update(overrides)
    return data


class HysteresisGovernorTests(unittest.TestCase):
    def test_hot_gpu_stays_paused_until_cool_period_elapsed(self):
        gov = HysteresisGovernor(resume_seconds=10)
        hot = healthy()
        hot["gpus"][0]["temperature_c"] = 81
        self.assertFalse(gov.decide(hot, now=0)["gpu_allowed"]["0"]["allowed"])
        cool = healthy()
        self.assertFalse(gov.decide(cool, now=1)["gpu_allowed"]["0"]["allowed"])
        self.assertFalse(gov.decide(cool, now=10)["gpu_allowed"]["0"]["allowed"])
        self.assertTrue(gov.decide(cool, now=11)["gpu_allowed"]["0"]["allowed"])

    def test_cpu_latch_requires_lower_load_and_cool_period(self):
        gov = HysteresisGovernor(resume_seconds=5)
        self.assertFalse(gov.decide(healthy(cpu_percent=90), now=0)["cpu_allowed"])
        self.assertFalse(gov.decide(healthy(cpu_percent=70), now=1)["cpu_allowed"])
        self.assertFalse(gov.decide(healthy(cpu_percent=60), now=2)["cpu_allowed"])
        self.assertTrue(gov.decide(healthy(cpu_percent=60), now=7)["cpu_allowed"])

    def test_unknown_gpu_temperature_latches_gpu(self):
        gov = HysteresisGovernor(resume_seconds=0)
        data = healthy()
        data["gpus"][0]["temperature_c"] = None
        self.assertFalse(gov.decide(data, now=0)["gpu_allowed"]["0"]["allowed"])


if __name__ == "__main__":
    unittest.main()
