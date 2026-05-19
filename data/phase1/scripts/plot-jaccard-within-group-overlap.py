#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "matplotlib>=3.7",
#   "pandas>=2.0",
#   "seaborn>=0.12",
# ]
# ///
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


def compute_jaccard(set1: set[str], set2: set[str]) -> float:
    intersection = set1 & set2
    union = set1 | set2
    if len(union) == 0:
        return 0.0
    return len(intersection) / len(union)


def compute_jaccard_group_overlap(
    input_files: list[str],
) -> tuple[dict[int, float], dict[int, list[float]]]:
    file_uris: dict[str, dict[int, set[str]]] = {}

    for file_path in input_files:
        df = pd.read_csv(
            file_path,
            sep="\t",
            names=["epoch", "timestamp", "feedContext", "uri"],
            dtype={"epoch": int, "timestamp": str, "feedContext": str, "uri": str},
        )

        epoch_uris: dict[int, set[str]] = {}
        for epoch, group in df.groupby("epoch"):
            uris = set(group["uri"].dropna())
            epoch_uris[epoch] = uris

        file_uris[file_path] = epoch_uris

    all_epochs = set()
    for epoch_uris in file_uris.values():
        all_epochs.update(epoch_uris.keys())

    pooled_jaccard: dict[int, float] = {}
    pairwise_jaccard: dict[int, list[float]] = {}

    for epoch in sorted(all_epochs):
        uri_sets = []
        for epoch_uris in file_uris.values():
            if epoch in epoch_uris:
                uri_sets.append(epoch_uris[epoch])

        if not uri_sets:
            continue

        intersection = set.intersection(*uri_sets)
        union = set.union(*uri_sets)

        if len(union) == 0:
            pooled_jaccard[epoch] = 0.0
        else:
            pooled_jaccard[epoch] = len(intersection) / len(union)

        pairwise_values = []
        files = list(file_uris.keys())
        for i in range(len(files)):
            for j in range(i + 1, len(files)):
                if epoch in file_uris[files[i]] and epoch in file_uris[files[j]]:
                    jaccard = compute_jaccard(
                        file_uris[files[i]][epoch], file_uris[files[j]][epoch]
                    )
                    pairwise_values.append(jaccard)

        if pairwise_values:
            pairwise_jaccard[epoch] = pairwise_values

    return pooled_jaccard, pairwise_jaccard


def plot_jaccard_group_overlap(
    pooled_jaccard: dict[int, float],
    pairwise_jaccard: dict[int, list[float]],
    title: str,
    num_instances: int,
) -> bytes:
    fig, ax = plt.subplots(figsize=(8, 4))

    colors = sns.color_palette("colorblind")

    pairwise_epochs = []
    pairwise_values = []
    for epoch in sorted(pairwise_jaccard.keys()):
        for jaccard in pairwise_jaccard[epoch]:
            pairwise_epochs.append(epoch)
            pairwise_values.append(jaccard)

    if pairwise_values:
        mean_pairwise = sum(pairwise_values) / len(pairwise_values)
        ax.scatter(
            pairwise_epochs,
            pairwise_values,
            color=colors[0],
            alpha=0.2,
            label=rf"pairwise (mean $= {mean_pairwise:.3f}$)",
        )

    pooled_epochs = sorted(pooled_jaccard.keys())
    pooled_values = [pooled_jaccard[e] for e in pooled_epochs]

    if pooled_values:
        mean_pooled = sum(pooled_values) / len(pooled_values)
        ax.scatter(
            pooled_epochs,
            pooled_values,
            color=colors[1],
            label=rf"pooled (mean $= {mean_pooled:.3f}$)",
        )

    ax.set_xlabel("Epoch (30-minute intervals)", fontsize=16)
    ax.set_ylabel("Jaccard Index", fontsize=16)
    ax.set_title(title, fontsize=20)
    ax.set_xlim(-8, 336 + 8)
    ax.set_ylim(-0.05, 1.05)
    ax.tick_params(axis="both", labelsize=14)

    ax.legend(loc="upper right", fontsize=14, ncol=1)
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

    pooled_jaccard, pairwise_jaccard = compute_jaccard_group_overlap(args.input_files)

    assert pooled_jaccard and pairwise_jaccard, "ERROR: No data found in input files"

    png_bytes = plot_jaccard_group_overlap(
        pooled_jaccard,
        pairwise_jaccard,
        title=args.title,
        num_instances=len(args.input_files),
    )

    sys.stdout.buffer.write(png_bytes)


if __name__ == "__main__":
    main()
