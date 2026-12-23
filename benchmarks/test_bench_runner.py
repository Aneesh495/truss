"""Verify benchmark process outcomes at the public runner entry point."""

from pathlib import Path
import platform
import subprocess
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest


class BenchmarkRunnerTests(unittest.TestCase):
    def test_missing_explicit_binary_cannot_fall_back_to_host_benchmark(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "benchmarks").mkdir()
            runner = root / "benchmarks" / "bench_runner.py"
            shutil.copyfile(Path(__file__).with_name("bench_runner.py"), runner)
            marker = root / "fallback-ran"
            (root / "Makefile").write_text("bench-c:\n\ttouch fallback-ran\n")
            result = subprocess.run(
                [sys.executable, str(runner), "--bin", str(root / "missing")],
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("Requested benchmark binary not found", result.stderr)
            self.assertFalse(marker.exists())
            fallback = subprocess.run([sys.executable, str(runner)], capture_output=True,
                                      text=True, timeout=10)
            self.assertEqual(fallback.returncode, 0, fallback.stdout + fallback.stderr)
            self.assertTrue(marker.exists())

    def test_unexecutable_explicit_binary_reports_clean_failure(self):
        runner = Path(__file__).with_name("bench_runner.py")
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "folder"
            folder.mkdir()
            file = Path(tmp) / "non-executable"
            file.write_text("not executable")
            for target in (folder, file):
                with self.subTest(target=target):
                    result = subprocess.run([sys.executable, str(runner), "--bin", str(target)],
                                            capture_output=True, text=True, timeout=10)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("Could not execute benchmark", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertNotIn("BENCHMARK RUNNER COMPLETED", result.stdout)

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
                self.assertIn(f"Host:       {platform.system()} {platform.machine()}", result.stdout)
                self.assertNotIn("Apple Silicon", result.stdout)
                self.assertNotIn("Autovectorization", result.stdout)
                self.assertNotIn("Pony 0.78.1", result.stdout)
                if exit_status:
                    self.assertNotIn("BENCHMARK RUNNER COMPLETED", result.stdout)
                    self.assertIn("native detail", result.stderr)
                else:
                    self.assertIn("BENCHMARK RUNNER COMPLETED", result.stdout)


if __name__ == "__main__":
    unittest.main()
