import unittest
from unittest.mock import patch

from scripts.hardware_check import inspect_hardware


class HardwareCheckTests(unittest.TestCase):
    @patch("scripts.hardware_check._nvidia_gpus", return_value=[])
    @patch("scripts.hardware_check._memory_bytes", return_value=(16 * 1024**3, 8 * 1024**3))
    @patch("scripts.hardware_check.os.cpu_count", return_value=8)
    def test_conservative_cpu_limit(self, _cpu, _memory, _gpus):
        report = inspect_hardware()
        self.assertEqual(report["recommendation"]["initial_cpu_worker_limit"], 2)
        self.assertEqual(report["gpus"], [])
        self.assertEqual(report["mode"], "read_only_hardware_check")

    @patch("scripts.hardware_check._nvidia_gpus", return_value=[
        {"index": 0, "name": "Test GPU", "memory_total_mib": 16000,
         "memory_free_mib": 15000, "temperature_c": 82,
         "utilization_percent": 0, "power_draw_w": 20, "power_limit_w": 300,
         "telemetry_source": "nvidia-smi"}
    ])
    @patch("scripts.hardware_check._memory_bytes", return_value=(16 * 1024**3, 8 * 1024**3))
    @patch("scripts.hardware_check.os.cpu_count", return_value=8)
    def test_hot_gpu_is_flagged_for_cooldown(self, _cpu, _memory, _gpus):
        report = inspect_hardware()
        self.assertEqual(report["recommendation"]["gpu_advice"][0]["state"], "cool_down")


if __name__ == "__main__":
    unittest.main()
