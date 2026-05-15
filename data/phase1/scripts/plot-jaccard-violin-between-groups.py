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
from matplotlib.lines import Line2D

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
) -> list[float]:
    treatment_uris = load_group_uris(treatment_files)
    control_uris = load_group_uris(control_files)

    common_epochs = set(treatment_uris.keys()) & set(control_uris.keys())

    jaccard_values: list[float] = []

    for epoch in sorted(common_epochs):
        treatment_set = treatment_uris[epoch]
        control_set = control_uris[epoch]

        intersection = treatment_set & control_set
        union = treatment_set | control_set

        if len(union) == 0:
            jaccard_index = 0.0
        else:
            jaccard_index = len(intersection) / len(union)

        jaccard_values.append(jaccard_index)

    return jaccard_values


def plot_jaccard_violin(groups_data: dict[str, list[float]]) -> bytes:
    plot_data = []

    group_order = [
        "requestLess",
        "requestMore",
        "clickthroughItem",
        "clickthroughAuthor",
        "clickthroughReposter",
        "clickthroughEmbed",
        "interactionSeen",
        "interactionLike",
        "interactionRepost",
        "interactionReply",
        "interactionQuote",
        "interactionShare",
    ]

    group_order = [g for g in group_order if g in groups_data]

    for group_name in group_order:
        jaccard_values = groups_data[group_name]
        for value in jaccard_values:
            plot_data.append({"Group": group_name, "Jaccard Index": value})

    df = pd.DataFrame(plot_data)

    fig, ax = plt.subplots(figsize=(10, 5))

    colors = sns.color_palette("colorblind")

    color_indices = (
        [1, 1]  # request*
        + [2, 2, 2, 2]  # clickthrough*
        + [3]  # interactionSeen
        + [4, 4, 4, 4, 4]  # interaction*
    )

    sns.violinplot(
        data=df,
        x="Group",
        y="Jaccard Index",
        order=group_order,
        cut=0,
        inner="quart",
        fill=False,
        ax=ax,
    )

    collections = [c for c in ax.collections if hasattr(c, "get_paths")]

    for i, group_name in enumerate(group_order):
        if i < len(collections) and i < len(color_indices):
            color_idx = color_indices[i]
            collections[i].set_edgecolor(colors[color_idx])

    lines = [line for line in ax.lines]

    for i, group_name in enumerate(group_order):
        line_start = i * 3
        if i < len(color_indices):
            color_idx = color_indices[i]
            for j in range(3):
                line_idx = line_start + j
                if line_idx < len(lines):
                    lines[line_idx].set_color(colors[color_idx])

    line_half_width = 0.3
    for i, group_name in enumerate(group_order):
        group_data = df[df["Group"] == group_name]["Jaccard Index"]
        if len(group_data) > 0:
            mean_val = group_data.mean()
            color_idx = color_indices[i] if i < len(color_indices) else 0
            ax.plot(
                [i - line_half_width, i + line_half_width],
                [mean_val, mean_val],
                color=colors[color_idx],
                linewidth=2,
                linestyle="-",
                zorder=10,
            )

    legend_elements = [
        Line2D([0], [0], color=colors[0], linewidth=2, linestyle="-", label="Mean"),
        Line2D([0], [0], color=colors[0], linewidth=1, linestyle=":", label="Q3"),
        Line2D([0], [0], color=colors[0], linewidth=1, linestyle="--", label="Median"),
        Line2D([0], [0], color=colors[0], linewidth=1, linestyle=":", label="Q1"),
    ]
    ax.legend(handles=legend_elements, loc="upper right", fontsize=12)

    short_labels = {
        "requestLess": "rLess",
        "requestMore": "rMore",
        "clickthroughItem": "cItem",
        "clickthroughAuthor": "cAuthor",
        "clickthroughReposter": "cReposter",
        "clickthroughEmbed": "cEmbed",
        "interactionSeen": "iSeen",
        "interactionLike": "iLike",
        "interactionRepost": "iRepost",
        "interactionReply": "iReply",
        "interactionQuote": "iQuote",
        "interactionShare": "iShare",
    }

    ax.set_xticks(range(len(group_order)))
    ax.set_xticklabels([short_labels.get(g, g) for g in group_order])

    ax.set_xlabel("Signal Group", fontsize=16)
    ax.set_ylabel("Jaccard Index", fontsize=16)
    ax.set_title("Between-Group Feed Overlap: Treatment v. Control", fontsize=20)
    ax.set_ylim(-0.05, 1.05)
    ax.tick_params(axis="both", labelsize=12)
    ax.grid(True, alpha=0.3, linewidth=0.5, axis="y")

    plt.tight_layout()

    buf = BytesIO()
    plt.savefig(buf, format="png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--control",
        nargs="+",
        required=True,
        help="TSV files for control group",
    )
    parser.add_argument(
        "--group",
        action="append",
        nargs="+",
        metavar=("NAME", "FILE"),
        help="Treatment group name followed by TSV files (can be repeated)",
    )

    args = parser.parse_args()
    assert args.control
    assert args.group

    groups_data: dict[str, list[float]] = {}

    for group_spec in args.group:
        assert len(group_spec) >= 2

        group_name = group_spec[0]
        treatment_files = group_spec[1:]

        if len(treatment_files) < 1:
            print(
                f"ERROR: Group '{group_name}' needs at least 1 treatment file",
                file=sys.stderr,
            )
            sys.exit(1)

        jaccard_values = compute_between_group_overlap(treatment_files, args.control)

        if not jaccard_values:
            print(
                f"ERROR: No data found for group '{group_name}'",
                file=sys.stderr,
            )
            sys.exit(1)

        groups_data[group_name] = jaccard_values

    png_bytes = plot_jaccard_violin(groups_data)
    sys.stdout.buffer.write(png_bytes)


if __name__ == "__main__":
    main()
