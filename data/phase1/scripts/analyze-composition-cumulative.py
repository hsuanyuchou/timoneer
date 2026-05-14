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
Phase 1 Composition Tests: Temporal Cumulative (ANOSIM + PERMANOVA)

Computes ANOSIM and PERMANOVA by aggregating data from T=0 to T at each timepoint.
Shows how test statistics evolve as more data accumulates over time.

- ANOSIM R(T): Rank-based test, sensitive to group separation
- PERMANOVA F(T): Distance-based test, sensitive to location and dispersion

Usage:
    uv run analyze-composition-cumulative.py [--max-timepoints N] [--permutations N]

Options:
    --max-timepoints N   Maximum time points to analyze (default: 144)
    --permutations N     Number of permutations for tests (default: 999)
    --interim-dir        Interim data directory (default: 1-interim)
    --output-dir         Output directory (default: 2-processed)
"""

import argparse
import subprocess
import sys
from pathlib import Path

import pandas as pd

# Import local utilities
sys.path.insert(0, str(Path(__file__).parent))
from data_utils import (
    CONTROL_SIGNALS,
    EXPERIMENTAL_SIGNALS,
    SIGNAL_MAP,
    load_all_bot_data,
)
from statistical_tests import build_composition_matrix, compute_composition_tests


def compute_temporal_cumulative_tests(
    bot_data,
    control_signals,
    experimental_signals,
    last_timepoint=None,
    permutations=999,
):
    """
    Compute ANOSIM and PERMANOVA where each point aggregates from T=0 to T.
    This shows how test statistics evolve as more data accumulates.
    """
    results = []

    # Determine the last timepoint available across all bots
    if last_timepoint is None:
        last_timepoint = 0
        for signal in [control_signals[0]] + experimental_signals:
            for replica, df in bot_data.get(signal, {}).items():
                n_times = df["timestamp"].nunique()
                # n_times is the count, so last index is n_times - 1
                last_timepoint = max(last_timepoint, n_times - 1)
        print(
            f"\nAuto-detected last timepoint: T={last_timepoint}"
        )

    print(
        f"\nComputing cumulative tests (ANOSIM + PERMANOVA, T=0 to T) from T=0 to T={last_timepoint}..."
    )
    print("  (Skipping any signal/timepoint combinations with insufficient data)")

    for t in range(last_timepoint + 1):
        print(f"  Cumulative to T={t} (progress: {t+1}/{last_timepoint+1})...", end="\r")

        for exp_signal in experimental_signals:
            # Build composition matrix aggregating from T=0 to T
            comp_df, grouping, sample_ids = build_composition_matrix(
                bot_data,
                control_signals,
                exp_signal,
                mode="cumulative",
                time_window=(0, t),
            )

            if comp_df is None:
                continue

            # Compute both ANOSIM and PERMANOVA efficiently
            try:
                test_results = compute_composition_tests(
                    comp_df, grouping, permutations=permutations
                )
                results.append(
                    {
                        "timepoint": t,
                        "signal": exp_signal,
                        "signal_name": SIGNAL_MAP[exp_signal],
                        "anosim_R": test_results["anosim_R"],
                        "anosim_p": test_results["anosim_p"],
                        "permanova_F": test_results["permanova_F"],
                        "permanova_p": test_results["permanova_p"],
                        "n_permutations": test_results["n_permutations"],
                        "random_seed": test_results["random_seed"],
                        "n_samples": len(sample_ids),
                    }
                )
            except Exception as e:
                print(
                    f"\nWarning: Tests failed at cumulative t={t} for {exp_signal}: {e}",
                    file=sys.stderr,
                )
                continue

    print("\n")
    return pd.DataFrame(results)


def generate_plot(input_tsv, output_png):
    """Call standalone plotting script to generate ANOSIM R visualization."""
    plot_script = Path(__file__).parent / "plot-anosim-r-cumulative.py"
    try:
        subprocess.run(
            ["uv", "run", str(plot_script), str(input_tsv), str(output_png)], check=True
        )
    except subprocess.CalledProcessError as e:
        print(f"\nWarning: ANOSIM plot generation failed: {e}", file=sys.stderr)


def generate_permanova_plot(input_tsv, output_png):
    """Call standalone plotting script to generate PERMANOVA F visualization."""
    plot_script = Path(__file__).parent / "plot-permanova-f-cumulative.py"
    try:
        subprocess.run(
            ["uv", "run", str(plot_script), str(input_tsv), str(output_png)], check=True
        )
    except subprocess.CalledProcessError as e:
        print(f"\nWarning: PERMANOVA plot generation failed: {e}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Temporal cumulative ANOSIM analysis")
    parser.add_argument(
        "--last-timepoint",
        type=int,
        default=None,
        help="Last timepoint to analyze, e.g., 144 means analyze T=0 through T=144 (default: None = auto-detect from data)",
    )
    parser.add_argument(
        "--permutations",
        type=int,
        default=999,
        help="Number of permutations for statistical tests",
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
    figures_dir = project_dir / "3-figures"
    figures_dir.mkdir(exist_ok=True)

    print("=" * 70)
    print("Phase 1 Composition Tests: Temporal Cumulative (ANOSIM + PERMANOVA)")
    print("=" * 70)

    # Load data
    print("\nLoading interim TSV files...")
    bot_data = load_all_bot_data(interim_dir)

    # Compute temporal cumulative tests
    results = compute_temporal_cumulative_tests(
        bot_data,
        CONTROL_SIGNALS,
        EXPERIMENTAL_SIGNALS,
        last_timepoint=args.last_timepoint,
        permutations=args.permutations,
    )

    if len(results) > 0:
        print("\n" + "=" * 70)
        print("TEMPORAL CUMULATIVE RESULTS (First 5 timepoints, all signals)")
        print("=" * 70)
        print(results.head(60).to_string(index=False))

        # Save results
        output_tsv = output_dir / "composition-temporal-cumulative.tsv"
        results.to_csv(output_tsv, sep="\t", index=False)
        print(f"\nSaved results to {output_tsv}")

        # Generate ANOSIM R plot using standalone script
        output_png = figures_dir / "anosim-temporal-cumulative.png"
        print(f"\nGenerating ANOSIM R(T) plot...")
        generate_plot(output_tsv, output_png)

        # Generate PERMANOVA F plot using standalone script
        output_png_permanova = figures_dir / "permanova-temporal-cumulative.png"
        print(f"\nGenerating PERMANOVA F(T) plot...")
        generate_permanova_plot(output_tsv, output_png_permanova)

    print("\n" + "=" * 70)
    print("Analysis complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()

