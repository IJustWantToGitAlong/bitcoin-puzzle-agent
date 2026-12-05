"""Known-answer and stdlib cross-checks for the CPython MT reference."""
import random
import unittest

from scripts.cpython_mt19937_reference import CPythonMT19937


class CPythonMT19937ReferenceTests(unittest.TestCase):
    def test_fixed_cpython_known_answers(self):
        vectors = [
            (0, 32, "d82c07cd"),
            (0, 64, "629f6fbed82c07cd"),
            (
                0,
                256,
                "f728b4fa42485e3a0a5d2f346baa9455"
                "e3e70682c2094cac629f6fbed82c07cd",
            ),
            (1, 32, "2265b1f5"),
            (1, 64, "91b7584a2265b1f5"),
            (
                1,
                256,
                "1e2feb89414c343c1027c4d1c386bbc4"
                "cd613e30d8f16adf91b7584a2265b1f5",
            ),
            (0x12345678, 256,
             "afba2837bc5ace38c2e05f9ed40cb916"
             "a23b4b1037c33e2df6af7e6fdc61f52d"),
            (0x123456789ABCDEF, 256,
             "be61aaa9319a22b382b1ae25dce12135"
             "470c2e3d64a9486c59363fc1e58d45a7"),
            (-(0x12345678), 256,
             "afba2837bc5ace38c2e05f9ed40cb916"
             "a23b4b1037c33e2df6af7e6fdc61f52d"),
        ]
        for seed, width, expected_hex in vectors:
            with self.subTest(seed=seed, width=width):
                actual = CPythonMT19937(seed).getrandbits(width)
                self.assertEqual(f"{actual:0{(width + 3) // 4}x}", expected_hex)

    def test_matches_cpython_random_for_multiple_widths_and_seeds(self):
        seeds = [0, 1, 0x12345678, 0x123456789ABCDEF,
                 (1 << 64) + 12345, -(1 << 80) + 17]
        widths = [1, 7, 31, 32, 33, 63, 64, 65, 127, 128, 255, 256, 257]
        for seed in seeds:
            for width in widths:
                with self.subTest(seed=seed, width=width):
                    expected = random.Random(seed).getrandbits(width)
                    actual = CPythonMT19937(seed).getrandbits(width)
                    self.assertEqual(actual, expected)

    def test_sequential_calls_match_cpython(self):
        seed = 0x123456789ABCDEF
        reference = CPythonMT19937(seed)
        oracle = random.Random(seed)
        for width in [32, 256, 5, 64, 129, 1, 256]:
            with self.subTest(width=width):
                self.assertEqual(reference.getrandbits(width),
                                 oracle.getrandbits(width))

    def test_argument_validation(self):
        with self.assertRaises(TypeError):
            CPythonMT19937("1")
        generator = CPythonMT19937(1)
        with self.assertRaises(ValueError):
            generator.getrandbits(-1)
        with self.assertRaises(TypeError):
            generator.getrandbits(1.5)
        self.assertEqual(generator.getrandbits(0), 0)


if __name__ == "__main__":
    unittest.main()
