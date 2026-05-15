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


def load_group_uris(input_files: list[str]) -> dict[int, set[str]]:
    epoch_uris: dict[int, set[str]] = defaultdict(set)

    for file_path in input_files:
        df = pd.read_csv(
            file_path,
            sep="\t",
            names=["epoch", "timestamp", "feedContext", "uri"],
            dtype={"epoch": int, "timestamp": str, "feedContext": str, "uri": str},
        )

        for epoch, group in df.groupby("epoch"):
            uris = set(group["uri"].dropna())
            epoch_uris[epoch].update(uris)

    return epoch_uris


def compute_between_group_overlap(
    treatment_files: list[str], control_files: list[str]
) -> dict[int, float]:
    treatment_uris = load_group_uris(treatment_files)
    control_uris = load_group_uris(control_files)

    common_epochs = set(treatment_uris.keys()) & set(control_uris.keys())

    jaccard_by_epoch: dict[int, float] = {}

    for epoch in sorted(common_epochs):
        treatment_set = treatment_uris[epoch]
        control_set = control_uris[epoch]

        intersection = treatment_set & control_set
        union = treatment_set | control_set

        if len(union) == 0:
            jaccard_index = 0.0
        else:
            jaccard_index = len(intersection) / len(union)

        jaccard_by_epoch[epoch] = jaccard_index

    return jaccard_by_epoch


def plot_between_group_overlap(
    jaccard_by_epoch: dict[int, float],
    title: str,
    num_treatment: int,
    num_control: int,
) -> bytes:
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
    ax.set_title(
        f"{title} (treatment n={num_treatment}, control n={num_control})", fontsize=20
    )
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
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--treatment",
        nargs="+",
        required=True,
        help="TSV files for treatment group (epoch, timestamp, feedContext, uri)",
    )
    parser.add_argument(
        "--control",
        nargs="+",
        required=True,
        help="TSV files for control group (epoch, timestamp, feedContext, uri)",
    )
    parser.add_argument(
        "--title",
        required=True,
        help="Plot title",
    )

    args = parser.parse_args()

    assert len(args.treatment) > 0
    assert len(args.control) > 0

    jaccard_by_epoch = compute_between_group_overlap(args.treatment, args.control)
    if not jaccard_by_epoch:
        print("ERROR: No common epochs found in input files", file=sys.stderr)
        sys.exit(1)

    png_bytes = plot_between_group_overlap(
        jaccard_by_epoch,
        title=args.title,
        num_treatment=len(args.treatment),
        num_control=len(args.control),
    )
    sys.stdout.buffer.write(png_bytes)


if __name__ == "__main__":
    main()
