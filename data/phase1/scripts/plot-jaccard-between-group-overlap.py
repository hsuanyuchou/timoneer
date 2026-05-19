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


def load_individual_uris(input_files: list[str]) -> dict[str, dict[int, set[str]]]:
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

    return file_uris


def compute_jaccard(set1: set[str], set2: set[str]) -> float:
    intersection = set1 & set2
    union = set1 | set2
    if len(union) == 0:
        return 0.0
    return len(intersection) / len(union)


def compute_between_group_overlap(
    treatment_files: list[str], control_files: list[str]
) -> tuple[dict[int, float], dict[int, list[float]]]:
    treatment_group = load_group_uris(treatment_files)
    control_group = load_group_uris(control_files)

    treatment_individual = load_individual_uris(treatment_files)
    control_individual = load_individual_uris(control_files)

    all_epochs = set()
    for epoch_uris in treatment_individual.values():
        all_epochs.update(epoch_uris.keys())
    for epoch_uris in control_individual.values():
        all_epochs.update(epoch_uris.keys())

    group_jaccard: dict[int, float] = {}
    instance_jaccard: dict[int, list[float]] = {}

    for epoch in sorted(all_epochs):
        if epoch in treatment_group and epoch in control_group:
            group_jaccard[epoch] = compute_jaccard(
                treatment_group[epoch], control_group[epoch]
            )

        pairwise_values = []
        for t_file, t_epochs in treatment_individual.items():
            for c_file, c_epochs in control_individual.items():
                if epoch in t_epochs and epoch in c_epochs:
                    jaccard = compute_jaccard(t_epochs[epoch], c_epochs[epoch])
                    pairwise_values.append(jaccard)

        if pairwise_values:
            instance_jaccard[epoch] = pairwise_values

    return group_jaccard, instance_jaccard


def plot_between_group_overlap(
    group_jaccard: dict[int, float],
    instance_jaccard: dict[int, list[float]],
    title: str,
    num_treatment: int,
    num_control: int,
) -> bytes:
    fig, ax = plt.subplots(figsize=(8, 4))

    colors = sns.color_palette("colorblind")

    instance_epochs = []
    instance_values = []
    for epoch in sorted(instance_jaccard.keys()):
        for jaccard in instance_jaccard[epoch]:
            instance_epochs.append(epoch)
            instance_values.append(jaccard)

    if instance_values:
        mean_instance = sum(instance_values) / len(instance_values)
        ax.scatter(
            instance_epochs,
            instance_values,
            color=colors[0],
            alpha=0.2,
            label=rf"pairwise (mean $= {mean_instance:.3f}$)",
        )

    group_epochs = sorted(group_jaccard.keys())
    group_values = [group_jaccard[e] for e in group_epochs]

    if group_values:
        mean_group = sum(group_values) / len(group_values)
        ax.scatter(
            group_epochs,
            group_values,
            color=colors[1],
            label=rf"pooled (mean $= {mean_group:.3f}$)",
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

    group_jaccard, instance_jaccard = compute_between_group_overlap(
        args.treatment, args.control
    )
    if not group_jaccard and not instance_jaccard:
        print("ERROR: No common epochs found in input files", file=sys.stderr)
        sys.exit(1)

    png_bytes = plot_between_group_overlap(
        group_jaccard,
        instance_jaccard,
        title=args.title,
        num_treatment=len(args.treatment),
        num_control=len(args.control),
    )
    sys.stdout.buffer.write(png_bytes)


if __name__ == "__main__":
    main()
