"""Verify benchmark process outcomes at the public runner entry point."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class BenchmarkRunnerTests(unittest.TestCase):
    def test_native_exit_controls_the_runner_result(self):
        runner = Path(__file__).with_name("bench_runner.py")
        for exit_status in (0, 7):
            with self.subTest(exit_status=exit_status), TemporaryDirectory() as tmp:
                shim = Path(tmp) / "benchmark"
                shim.write_text(
                    f"#!/bin/sh\nprintf 'native output\\n'\nprintf 'native detail\\n' >&2\nexit {exit_status}\n"
                )
                shim.chmod(0o700)
                result = subprocess.run(
                    [sys.executable, str(runner), "--bin", str(shim)],
                    capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(result.returncode, exit_status)
                self.assertIn("native output", result.stdout)
                if exit_status:
                    self.assertNotIn("BENCHMARK RUNNER COMPLETED", result.stdout)
                    self.assertIn("native detail", result.stderr)
                else:
                    self.assertIn("BENCHMARK RUNNER COMPLETED", result.stdout)


if __name__ == "__main__":
    unittest.main()
