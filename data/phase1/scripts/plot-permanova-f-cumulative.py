#!/usr/bin/env -S uv run --script
#
# /// script
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
# ]
# ///
"""
Plot PERMANOVA F(T) Temporal Cumulative

Reads composition-temporal-cumulative.tsv and generates F(T) plot showing
personalization dynamics as data accumulates from T=0 to T.

Usage:
    uv run plot-permanova-f-cumulative.py [INPUT_TSV] [OUTPUT_PNG]

Arguments:
    INPUT_TSV    Path to temporal cumulative TSV (default: 3-figures/composition-temporal-cumulative.tsv)
    OUTPUT_PNG   Output plot path (default: 3-figures/permanova-temporal-cumulative.png)
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Signal mapping (12 experimental signals)
SIGNAL_MAP = {
    "rL": "requestLess",
    "rM": "requestMore",
    "cI": "clickthroughItem",
    "cA": "clickthroughAuthor",
    "cR": "clickthroughReposter",
    "cE": "clickthroughEmbed",
    "iS": "interactionSeen",
    "iL": "interactionLike",
    "iR": "interactionRepost",
    "iC": "interactionReply",
    "iQ": "interactionQuote",
    "iX": "interactionShare",
}

EXPERIMENTAL_SIGNALS = list(SIGNAL_MAP.keys())


def plot_temporal_cumulative(temporal_results, output_path):
    """Plot cumulative PERMANOVA F(T=0 to T) over time for each signal type."""
    fig, ax = plt.subplots(figsize=(12, 6))

    for signal in EXPERIMENTAL_SIGNALS:
        signal_data = temporal_results[temporal_results["signal"] == signal]
        if len(signal_data) > 0:
            ax.plot(
                signal_data["timepoint"],
                signal_data["permanova_F"],
                label=SIGNAL_MAP[signal],
                marker="o",
                markersize=3,
                alpha=0.7,
            )

    ax.axhline(y=0, color="gray", linestyle="--", alpha=0.5, label="No effect (F=0)")
    ax.set_xlabel("Time Point (cumulative window: T=0 to T)")
    ax.set_ylabel("PERMANOVA F Statistic (pseudo-F)")

    # Use symlog scale: linear for |y| <= linthresh, log for |y| > linthresh
    # linthresh=10: linear region from -10 to 10
    # linscale controls the steepness in the transition region
    ax.set_yscale("symlog", linthresh=10, linscale=0.5)

    # Set custom y-axis ticks: 0-10 linear (every 2), then 10^2, 10^3
    yticks = [0, 2, 4, 6, 8, 10, 100, 1000]
    ax.set_yticks(yticks)
    ax.set_yticklabels([str(y) if y <= 10 else f"$10^{{{int(np.log10(y))}}}$" for y in yticks])

    # Set y-axis limits to avoid too much space below 0
    ax.set_ylim(bottom=-2)

    ax.set_title("Temporal Cumulative: PERMANOVA F from T=0 to T")
    ax.legend(bbox_to_anchor=(1.05, 1), loc="upper left", fontsize=8)
    ax.grid(True, alpha=0.3, which="both")
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    print(f"Saved temporal cumulative plot to {output_path}")


def main():
    # Default paths
    script_dir = Path(__file__).parent
    project_dir = script_dir.parent
    default_input = project_dir / "3-figures" / "composition-temporal-cumulative.tsv"
    default_output = project_dir / "3-figures" / "permanova-temporal-cumulative.png"

    # Parse arguments
    if len(sys.argv) > 2:
        input_path = Path(sys.argv[1])
        output_path = Path(sys.argv[2])
    elif len(sys.argv) > 1:
        input_path = Path(sys.argv[1])
        output_path = default_output
    else:
        input_path = default_input
        output_path = default_output

    # Load data
    print(f"Loading data from {input_path}...")
    results = pd.read_csv(input_path, sep="\t")

    # Generate plot
    print(f"Generating plot...")
    plot_temporal_cumulative(results, output_path)
    print("Done!")


if __name__ == "__main__":
    main()
