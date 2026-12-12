import unittest

from scripts.puzzle71_opencl_probe import probe_opencl


class FakeDeviceType:
    @staticmethod
    def to_string(value):
        return "GPU" if value == 4 else "CPU"


class FakeDevice:
    name = "Test GPU"
    vendor = "Test Vendor"
    type = 4
    version = "OpenCL 3.0"
    driver_version = "1.2.3"
    max_compute_units = 24
    global_mem_size = 8 * 1024**3
    max_clock_frequency = 1800
    max_work_group_size = 256


class FakePlatform:
    name = "Test Platform"
    vendor = "Test Vendor"
    version = "OpenCL 3.0"

    def get_devices(self):
        return [FakeDevice()]


class FakeOpenCL:
    device_type = FakeDeviceType

    @staticmethod
    def get_platforms():
        return [FakePlatform()]


class EmptyOpenCL:
    device_type = FakeDeviceType

    @staticmethod
    def get_platforms():
        return []


class BrokenOpenCL:
    device_type = FakeDeviceType

    @staticmethod
    def get_platforms():
        raise RuntimeError("ICD loader unavailable")


class OpenCLProbeTests(unittest.TestCase):
    def test_reports_device_capabilities_without_claiming_benchmark(self):
        result = probe_opencl(FakeOpenCL)
        self.assertEqual(result["status"], "devices_found")
        self.assertEqual(result["devices"][0]["type"], "GPU")
        self.assertEqual(result["devices"][0]["global_memory_bytes"], 8 * 1024**3)
        self.assertEqual(result["kernel_benchmark"], "not_implemented")

    def test_reports_empty_platform_list(self):
        result = probe_opencl(EmptyOpenCL)
        self.assertEqual(result["status"], "no_opencl_devices")
        self.assertEqual(result["devices"], [])

    def test_reports_opencl_loader_failure(self):
        result = probe_opencl(BrokenOpenCL)
        self.assertEqual(result["status"], "no_usable_opencl_platform")
        self.assertIn("ICD loader unavailable", result["error"])


if __name__ == "__main__":
    unittest.main()
