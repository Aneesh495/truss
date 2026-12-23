#!/usr/bin/env python3
"""
Truss Master Benchmark Orchestration Suite
Executes the comprehensive suite of micro-benchmarks and datapath evaluations,
compiling performance summaries and latency percentiles.
"""

import argparse
import os
import platform
import subprocess
import sys
import time


DEFAULT_BINARY = "bin/c_fastpath_bench"


def run_c_microbenchmarks(bin_path: str | None) -> int:
    """Run native C fastpath micro-benchmarks."""
    print("=================================================================")
    print(" 1. EXECUTING C FASTPATH MICRO-BENCHMARKS                        ")
    print("=================================================================")
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    full_bin = os.path.join(root_dir, bin_path if bin_path is not None else DEFAULT_BINARY)

    if not os.path.exists(full_bin):
        if bin_path is not None:
            print(f"[ERROR] Requested benchmark binary not found: {full_bin}", file=sys.stderr)
            return 1
        print(f"[WARN] Benchmark binary not found at {full_bin}. Compiling with make...")
        return subprocess.run(["make", "bench-c"], cwd=root_dir).returncode

    try:
        res = subprocess.run([full_bin], capture_output=True, text=True, cwd=root_dir)
    except OSError as exc:
        print(f"[ERROR] Could not execute benchmark {full_bin}: {exc}", file=sys.stderr)
        return 1
    print(res.stdout)
    if res.returncode != 0:
        print(f"[ERROR] Micro-benchmark failed with code {res.returncode}", file=sys.stderr)
        print(res.stderr, file=sys.stderr)
    return res.returncode


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="bench_runner",
        description="Truss Master Benchmark Orchestration Suite"
    )
    parser.add_argument(
        "--bin",
        help="Path to C fastpath benchmark binary (default: bin/c_fastpath_bench)"
    )

    args = parser.parse_args()

    t_start = time.perf_counter()
    print("=================================================================")
    print("          TRUSS 5G USER PLANE FUNCTION BENCHMARK SUITE           ")
    print("=================================================================")
    print(f"Start Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Host:       {platform.system()} {platform.machine()}")
    print("=================================================================\n")

    status = run_c_microbenchmarks(args.bin)
    if status:
        return status if status > 0 else 128 - status

    elapsed = time.perf_counter() - t_start
    print("=================================================================")
    print(f" BENCHMARK RUNNER COMPLETED IN {elapsed:.2f}s")
    print("=================================================================")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
