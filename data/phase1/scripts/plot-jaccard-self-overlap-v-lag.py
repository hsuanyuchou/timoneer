#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "matplotlib>=3.7",
#   "pandas>=2.0",
#   "seaborn>=0.12",
#   "numpy>=1.24",
# ]
# ///
import argparse
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"

GROUP_ORDER = [
    "Public",
    "requestLess",
    "requestMore",
    "clickthroughItem",
    "clickthroughAuthor",
    "clickthroughReposter",
    "clickthroughEmbed",
    "Control",
    "interactionSeen",
    "interactionLike",
    "interactionRepost",
    "interactionReply",
    "interactionQuote",
    "interactionShare",
]

COLOR_INDICES = (
    [0]  # Public
    + [1, 1]  # request*
    + [2, 2, 2, 2]  # clickthrough*
    + [0]  # Control
    + [3]  # interactionSeen
    + [4, 4, 4, 4, 4]  # interaction*
)


def color_map(present_groups: list[str], colors: list) -> dict[str, tuple]:
    return {
        group_name: colors[COLOR_INDICES[GROUP_ORDER.index(group_name)]]
        for group_name in present_groups
    }


def calculate_jaccard_index(set_a: set, set_b: set) -> float:
    if len(set_a) == 0 and len(set_b) == 0:
        return 1.0
    union = len(set_a | set_b)
    if union == 0:
        return 1.0
    return len(set_a & set_b) / union


def group_mean_by_delta(
    input_files: list[str], delta_values: list[int]
) -> dict[int, float]:
    all_values: dict[int, list[float]] = {d: [] for d in delta_values}

    for f in input_files:
        df = pd.read_csv(
            f,
            sep="\t",
            names=["epoch", "timestamp", "feedContext", "uri"],
            dtype={"epoch": int, "timestamp": str, "feedContext": str, "uri": str},
        )
        epoch_sets = [set(group["uri"].dropna()) for _, group in df.groupby("epoch")]
        for d in delta_values:
            for i in range(len(epoch_sets) - d):
                all_values[d].append(
                    calculate_jaccard_index(epoch_sets[i], epoch_sets[i + d])
                )

    return {d: float(np.mean(v)) if v else float("nan") for d, v in all_values.items()}


def plot(
    groups_data: dict[str, dict[int, float]],
    delta_values: list[int],
) -> None:
    colors = sns.color_palette("colorblind")
    present_groups = [g for g in GROUP_ORDER if g in groups_data]
    cmap = color_map(present_groups, colors)

    fig, ax = plt.subplots(figsize=(8, 4))

    for group_name in present_groups:
        curve = groups_data[group_name]
        x = delta_values
        y = [curve[d] for d in x]
        ax.plot(x, y, color=cmap[group_name], label=group_name)

    ax.set_xlabel(r"Time lag $\Delta t$ (30-minute epochs)", fontsize=16)
    ax.set_ylabel("Mean Jaccard Index", fontsize=16)
    ax.set_title("Self-Overlap Decay vs. Time Lag", fontsize=20)
    # ax.set_ylim(-0.05, 1.05)
    ax.tick_params(axis="both", labelsize=14)
    ax.grid(True, alpha=0.3, linewidth=0.5)

    handles_by_label = {h.get_label(): h for h in ax.get_lines()}
    ordered_handles = [
        handles_by_label[g] for g in GROUP_ORDER if g in handles_by_label
    ]
    ordered_labels = [g for g in GROUP_ORDER if g in handles_by_label]

    ax.legend(
        ordered_handles,
        ordered_labels,
        loc="upper right",
        fontsize=14,
        ncol=2,
    )

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", dpi=300, bbox_inches="tight")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--group", action="append", nargs="+", metavar=("NAME", "FILE"))
    args = parser.parse_args()
    assert args.group, "At least one --group is required"

    delta_values = list(range(1, 65))
    groups_data: dict[str, dict[int, float]] = {}

    for group_spec in args.group:
        assert len(group_spec) >= 2, "Each --group needs a name and at least one file"
        group_name = group_spec[0]
        input_files = group_spec[1:]
        print(
            f"Reading {len(input_files)} files for'{group_name}'...",
            file=sys.stderr,
        )
        groups_data[group_name] = group_mean_by_delta(input_files, delta_values)

    plot(groups_data, delta_values)


if __name__ == "__main__":
    main()
