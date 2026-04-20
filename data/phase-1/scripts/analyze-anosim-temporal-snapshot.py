#!/usr/bin/env -S uv run --script
#
# /// script
# dependencies = [
#   "numpy>=1.24",
#   "pandas>=2.0",
#   "scikit-bio>=0.6",
#   "matplotlib>=3.7",
# ]
# ///
"""
Phase 1 ANOSIM Analysis: Temporal Snapshot (R(t))

Computes ANOSIM at each individual time point t to show personalization onset
and dynamics. R(t) indicates how different control vs experimental feeds are
at each specific timepoint.

Usage:
    uv run analyze-anosim-temporal-snapshot.py [--max-timepoints N]

Options:
    --max-timepoints N   Maximum time points to analyze (default: 144)
    --interim-dir        Interim data directory (default: 1-interim)
    --output-dir         Output directory (default: 2-processed)
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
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


def compute_temporal_snapshot_anosim(
    bot_data, control_signals, experimental_signals, max_timepoints=144
):
    """Compute ANOSIM R(t) at each time point t."""
    results = []

    # Get number of available time points (use minimum across all bots)
    min_timepoints = max_timepoints
    for signal in [control_signals[0]] + experimental_signals:
        for replica, df in bot_data.get(signal, {}).items():
            n_times = df["timestamp"].nunique()
            min_timepoints = min(min_timepoints, n_times)

    print(f"\nComputing temporal snapshot ANOSIM for {min_timepoints} time points...")

    for t in range(min_timepoints):
        print(f"  Time point {t+1}/{min_timepoints}...", end="\r")

        for exp_signal in experimental_signals:
            # Build composition matrix for this time point
            comp_df, grouping, sample_ids = build_composition_matrix(
                bot_data, control_signals, exp_signal, mode="snapshot", time_index=t
            )

            if comp_df is None:
                continue

            # Compute ANOSIM
            try:
                anosim_result = compute_anosim_for_composition(comp_df, grouping)
                results.append(
                    {
                        "timepoint": t,
                        "signal": exp_signal,
                        "signal_name": SIGNAL_MAP[exp_signal],
                        "R": anosim_result["test statistic"],
                        "p_value": anosim_result["p-value"],
                        "n_samples": len(sample_ids),
                    }
                )
            except Exception as e:
                print(
                    f"\nWarning: ANOSIM failed at t={t} for {exp_signal}: {e}",
                    file=sys.stderr,
                )
                continue

    print("\n")
    return pd.DataFrame(results)


def plot_temporal_snapshot(temporal_results, output_path):
    """Plot R(t) over time for each signal type."""
    fig, ax = plt.subplots(figsize=(12, 6))

    for signal in EXPERIMENTAL_SIGNALS:
        signal_data = temporal_results[temporal_results["signal"] == signal]
        if len(signal_data) > 0:
            ax.plot(
                signal_data["timepoint"],
                signal_data["R"],
                label=SIGNAL_MAP[signal],
                marker="o",
                markersize=3,
                alpha=0.7,
            )

    ax.axhline(y=0, color="gray", linestyle="--", alpha=0.5, label="No effect (R=0)")
    ax.axhline(
        y=0.75, color="red", linestyle="--", alpha=0.3, label="Strong effect (R=0.75)"
    )
    ax.set_xlabel("Time Point (feed refresh index)")
    ax.set_ylabel("ANOSIM R Statistic")
    ax.set_title("Temporal Snapshot: R(t) at Each Timepoint")
    ax.legend(bbox_to_anchor=(1.05, 1), loc="upper left", fontsize=8)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    print(f"\nSaved temporal snapshot plot to {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Temporal snapshot ANOSIM analysis")
    parser.add_argument(
        "--max-timepoints",
        type=int,
        default=144,
        help="Maximum time points to analyze",
    )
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
    print("Phase 1 ANOSIM Analysis: Temporal Snapshot (R(t))")
    print("=" * 70)

    # Load data
    print("\nLoading interim TSV files...")
    bot_data = load_all_bot_data(interim_dir)

    # Compute temporal snapshot ANOSIM
    results = compute_temporal_snapshot_anosim(
        bot_data, CONTROL_SIGNALS, EXPERIMENTAL_SIGNALS, max_timepoints=args.max_timepoints
    )

    if len(results) > 0:
        print("\n" + "=" * 70)
        print("TEMPORAL SNAPSHOT RESULTS (First 5 timepoints, all signals)")
        print("=" * 70)
        print(results.head(60).to_string(index=False))

        # Save results
        output_tsv = output_dir / "anosim-temporal-snapshot.tsv"
        results.to_csv(output_tsv, sep="\t", index=False)
        print(f"\nSaved results to {output_tsv}")

        # Plot dynamics
        output_png = output_dir / "anosim-temporal-snapshot.png"
        plot_temporal_snapshot(results, output_png)

    print("\n" + "=" * 70)
    print("Analysis complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
