#!/usr/bin/env -S uv run --script
#
# /// script
# dependencies = [
#   "numpy>=1.24",
#   "pandas>=2.0",
#   "scikit-bio>=0.6",
# ]
# ///
"""
Phase 1 ANOSIM Analysis: Aggregated (All Timepoints)

Computes ANOSIM on aggregated data across all (or windowed) time points.
Provides steady-state analysis by comparing control vs experimental signals
after aggregating their feed composition distributions.

Usage:
    uv run analyze-anosim-aggregated.py [--window-start T] [--window-end T]

Options:
    --window-start T   Start time index (default: 0, use all from start)
    --window-end T     End time index (default: None, use all to end)
    --processed-dir    Processed data directory (default: processed)
    --output-dir       Output directory (default: analysis)
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

# Import local utilities
sys.path.insert(0, str(Path(__file__).parent))
from anosim_composition import build_composition_matrix, compute_anosim_for_composition
from anosim_lib import (
    CONTROL_SIGNALS,
    EXPERIMENTAL_SIGNALS,
    SIGNAL_MAP,
    load_all_bot_data,
)


def compute_aggregated_anosim(
    bot_data, control_signals, experimental_signals, window_start=None, window_end=None
):
    """Compute ANOSIM on aggregated data across all (or windowed) time points."""
    if window_start is None and window_end is None:
        print(f"\nComputing aggregated ANOSIM (all time points)...")
    else:
        print(
            f"\nComputing aggregated ANOSIM (time window: T={window_start} to T={window_end})..."
        )

    results = []
    time_window = (
        (window_start or 0, window_end) if (window_start or window_end) else None
    )

    for exp_signal in experimental_signals:
        # Build composition matrix using shared utility
        comp_df, grouping, sample_ids = build_composition_matrix(
            bot_data,
            control_signals,
            exp_signal,
            mode="aggregated",
            time_window=time_window,
        )

        if comp_df is None:
            print(f"  Skipping {exp_signal}: insufficient samples")
            continue

        print(
            f"  {SIGNAL_MAP[exp_signal]}: {len(sample_ids)} samples, {comp_df.shape[1]} feedContexts"
        )

        # Compute ANOSIM using shared utility
        try:
            anosim_result = compute_anosim_for_composition(comp_df, grouping)
            results.append(
                {
                    "signal": exp_signal,
                    "signal_name": SIGNAL_MAP[exp_signal],
                    "R": anosim_result["test statistic"],
                    "p_value": anosim_result["p-value"],
                    "n_samples": len(sample_ids),
                    "n_feedContexts": comp_df.shape[1],
                }
            )
            print(
                f"    R = {anosim_result['test statistic']:.3f}, p = {anosim_result['p-value']:.3f}"
            )
        except Exception as e:
            print(f"  Error computing ANOSIM for {exp_signal}: {e}", file=sys.stderr)
            continue

    return pd.DataFrame(results)


def main():
    parser = argparse.ArgumentParser(description="Aggregated ANOSIM analysis")
    parser.add_argument(
        "--window-start", type=int, default=None, help="Start time index"
    )
    parser.add_argument("--window-end", type=int, default=None, help="End time index")
    parser.add_argument(
        "--interim-dir",
        type=str,
        default="1-interim",
        help="Interim data directory",
    )
    parser.add_argument(
        "--output-dir", type=str, default="2-processed", help="Output directory"
    )
    args = parser.parse_args()

    # Setup paths
    project_dir = Path(__file__).parent.parent  # Go up from scripts/ to phase-1/
    interim_dir = project_dir / args.interim_dir
    output_dir = project_dir / args.output_dir
    output_dir.mkdir(exist_ok=True)

    print("=" * 70)
    print("Phase 1 ANOSIM Analysis: Aggregated (Steady-State)")
    print("=" * 70)

    # Load data
    print("\nLoading interim TSV files...")
    bot_data = load_all_bot_data(interim_dir)

    # Compute aggregated ANOSIM
    results = compute_aggregated_anosim(
        bot_data,
        CONTROL_SIGNALS,
        EXPERIMENTAL_SIGNALS,
        window_start=args.window_start,
        window_end=args.window_end,
    )

    if len(results) > 0:
        results = results.sort_values("R", ascending=False)
        print("\n" + "=" * 70)
        print("AGGREGATED ANOSIM RESULTS")
        print("=" * 70)
        print(results.to_string(index=False))

        # Save results
        output_name = "anosim-aggregated"
        if args.window_start or args.window_end:
            output_name = f"{output_name}-window-{args.window_start or 0}-{args.window_end or 'end'}"
        output_path = output_dir / f"{output_name}.tsv"
        results.to_csv(output_path, sep="\t", index=False)
        print(f"\nSaved results to {output_path}")

    print("\n" + "=" * 70)
    print("Analysis complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
