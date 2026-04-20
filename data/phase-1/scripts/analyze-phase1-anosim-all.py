#!/usr/bin/env -S uv run --script
#
# /// script
# dependencies = []
# ///
"""
Phase 1 ANOSIM Analysis: All Analyses (Orchestrator)

Runs all three ANOSIM analyses sequentially:
1. Aggregated (steady-state)
2. Temporal snapshot (R(t) at each timepoint)
3. Temporal cumulative (R from T=0 to T)

This is equivalent to running the original analyze-phase1-anosim.py.

Usage:
    uv run analyze-phase1-anosim-all.py [--max-timepoints N]

Options:
    --max-timepoints N   Maximum time points for temporal analyses (default: 144)
"""

import argparse
import subprocess
import sys
from pathlib import Path


def run_script(script_name, extra_args=None):
    """Run a script and return success status."""
    script_path = Path(__file__).parent / script_name
    cmd = ["uv", "run", str(script_path)]
    if extra_args:
        cmd.extend(extra_args)

    print(f"\n{'=' * 70}")
    print(f"Running: {script_name}")
    print(f"{'=' * 70}")

    result = subprocess.run(cmd)
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(description="Run all ANOSIM analyses")
    parser.add_argument(
        "--max-timepoints",
        type=int,
        default=144,
        help="Maximum time points for temporal analyses",
    )
    args = parser.parse_args()

    print("=" * 70)
    print("Phase 1 ANOSIM Analysis: Complete Pipeline")
    print("=" * 70)

    # Track success/failure
    results = {}

    # Run aggregated analysis
    results["aggregated"] = run_script("analyze-anosim-aggregated.py")

    # Run temporal snapshot analysis
    results["snapshot"] = run_script(
        "analyze-anosim-temporal-snapshot.py",
        ["--max-timepoints", str(args.max_timepoints)],
    )

    # Run temporal cumulative analysis
    results["cumulative"] = run_script(
        "analyze-anosim-temporal-cumulative.py",
        ["--max-timepoints", str(args.max_timepoints)],
    )

    # Summary
    print("\n" + "=" * 70)
    print("PIPELINE SUMMARY")
    print("=" * 70)
    for analysis, success in results.items():
        status = "✓ SUCCESS" if success else "✗ FAILED"
        print(f"{analysis:20s} {status}")

    # Exit with error if any script failed
    if not all(results.values()):
        print("\nSome analyses failed!")
        sys.exit(1)

    print("\nAll analyses completed successfully!")


if __name__ == "__main__":
    main()
