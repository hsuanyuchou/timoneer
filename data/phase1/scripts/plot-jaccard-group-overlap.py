#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "matplotlib>=3.7",
#   "pandas>=2.0",
#   "seaborn>=0.12",
# ]
# ///

"""
Plot Jaccard Index (intersection over union) across multiple bot instances over time.

Given N input TSV files (one per bot instance in a signal group), compute for each epoch t:
  J(t) = |A(t) ∩ B(t) ∩ ... ∩ N(t)| / |A(t) ∪ B(t) ∪ ... ∪ N(t)|

where A(t) is the set of URIs in bot A's feed at epoch t.

Outputs PNG plot to stdout.
"""

import argparse
import sys
from collections import defaultdict
from io import BytesIO

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def compute_jaccard_group_overlap(input_files: list[str]) -> dict[int, float]:
    """
    Compute Jaccard Index across all bot instances for each epoch.

    Args:
        input_files: List of TSV file paths, one per bot instance

    Returns:
        Dictionary mapping epoch -> Jaccard Index
    """
    # Load all files and group URIs by epoch
    epoch_uris: dict[int, list[set[str]]] = defaultdict(list)

    for file_path in input_files:
        df = pd.read_csv(
            file_path,
            sep="\t",
            names=["epoch", "timestamp", "feedContext", "uri"],
            dtype={"epoch": int, "timestamp": str, "feedContext": str, "uri": str},
        )

        # Group URIs by epoch for this bot
        for epoch, group in df.groupby("epoch"):
            uris = set(group["uri"].dropna())
            epoch_uris[epoch].append(uris)

    # Compute Jaccard Index for each epoch
    jaccard_by_epoch: dict[int, float] = {}

    for epoch, uri_sets in sorted(epoch_uris.items()):
        if not uri_sets:
            jaccard_by_epoch[epoch] = 0.0
            continue

        # Intersection: URIs present in ALL instances
        intersection = set.intersection(*uri_sets)

        # Union: URIs present in ANY instance
        union = set.union(*uri_sets)

        if len(union) == 0:
            jaccard_index = 0.0
        else:
            jaccard_index = len(intersection) / len(union)

        jaccard_by_epoch[epoch] = jaccard_index

    return jaccard_by_epoch


def plot_jaccard_group_overlap(
    jaccard_by_epoch: dict[int, float],
    title: str,
    num_instances: int,
) -> bytes:
    """
    Plot Jaccard Index over time.

    Args:
        jaccard_by_epoch: Dictionary mapping epoch -> Jaccard Index
        title: Plot title
        num_instances: Number of bot instances in the group

    Returns:
        PNG image as bytes
    """
    epochs = sorted(jaccard_by_epoch.keys())
    jaccard_values = [jaccard_by_epoch[e] for e in epochs]
    mean_jaccard = sum(jaccard_values) / len(jaccard_values)

    fig, ax = plt.subplots(figsize=(10, 6))

    colors = sns.color_palette("colorblind")
    color = colors[0]

    ax.scatter(epochs, jaccard_values, s=10, color=color, alpha=0.3)
    ax.axhline(
        y=mean_jaccard,
        color=color,
        linewidth=1.5,
        label=f"mean={mean_jaccard:.3f}",
    )

    ax.set_xlabel("Epoch (30-minute intervals)", fontsize=16)
    ax.set_ylabel("Jaccard Index (Intersection over Union)", fontsize=16)
    ax.set_title(f"{title} (n={num_instances})", fontsize=20)
    ax.set_xlim(-8, 336 + 8)
    ax.set_ylim(-0.05, 1.05)
    ax.tick_params(axis="both", labelsize=14)

    ax.legend(loc="best", fontsize=11, ncol=1)
    ax.grid(True, alpha=0.3, linewidth=0.5)

    plt.tight_layout()

    buf = BytesIO()
    plt.savefig(buf, format="png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(
        description="Plot Jaccard Index across multiple bot instances over time"
    )
    parser.add_argument(
        "input_files",
        nargs="+",
        help="TSV files (epoch, timestamp, feedContext, uri), one per bot instance",
    )
    parser.add_argument(
        "--title",
        required=True,
        help="Plot title",
    )

    args = parser.parse_args()

    if len(args.input_files) < 2:
        print(
            "ERROR: Need at least 2 input files to compute group overlap",
            file=sys.stderr,
        )
        sys.exit(1)

    jaccard_by_epoch = compute_jaccard_group_overlap(args.input_files)

    if not jaccard_by_epoch:
        print("ERROR: No data found in input files", file=sys.stderr)
        sys.exit(1)

    png_bytes = plot_jaccard_group_overlap(
        jaccard_by_epoch,
        title=args.title,
        num_instances=len(args.input_files),
    )

    sys.stdout.buffer.write(png_bytes)


if __name__ == "__main__":
    main()
