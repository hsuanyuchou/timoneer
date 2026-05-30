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


def compute_jaccard(set1: set[str], set2: set[str]) -> float:
    intersection = set1 & set2
    union = set1 | set2
    if len(union) == 0:
        return 0.0
    return len(intersection) / len(union)


def compute_jaccard_group_overlap(input_files: list[str]) -> list[float]:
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

    jaccard_values: list[float] = []

    for epoch in sorted(all_epochs):
        files = list(file_uris.keys())
        for i in range(len(files)):
            for j in range(i + 1, len(files)):
                if epoch in file_uris[files[i]] and epoch in file_uris[files[j]]:
                    jaccard = compute_jaccard(
                        file_uris[files[i]][epoch], file_uris[files[j]][epoch]
                    )
                    jaccard_values.append(jaccard)

    return jaccard_values


def plot_jaccard_violin(groups_data: dict[str, list[float]]) -> bytes:
    plot_data = []

    for group_name, jaccard_values in groups_data.items():
        for value in jaccard_values:
            plot_data.append({"Group": group_name, "Jaccard Index": value})

    df = pd.DataFrame(plot_data)

    group_order = [
        "Control",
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

    fig, ax = plt.subplots(figsize=(10, 5))

    colors = sns.color_palette("colorblind")

    color_indices = (
        [0]  # Control
        + [1, 1]  # request*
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

    # Color each violin
    collections = [c for c in ax.collections if hasattr(c, "get_paths")]
    for i, group_name in enumerate(group_order):
        if i < len(collections):
            color_idx = color_indices[i]
            collections[i].set_edgecolor(colors[color_idx])

    # Color quartile lines
    lines = [line for line in ax.lines]
    for i, group_name in enumerate(group_order):
        line_start = i * 3
        color_idx = color_indices[i]

        for j in range(3):
            line_idx = line_start + j
            if line_idx < len(lines):
                lines[line_idx].set_color(colors[color_idx])

    # Plot mean lines
    line_half_width = 0.075
    for i, group_name in enumerate(group_order):
        group_data = df[df["Group"] == group_name]["Jaccard Index"]
        if len(group_data) > 0:
            group_mean = group_data.mean()
            color_idx = color_indices[i]
            ax.plot(
                [i - line_half_width, i + line_half_width],
                [group_mean, group_mean],
                color=colors[color_idx],
                linewidth=2,
                linestyle="-",
                zorder=10,
            )

    legend_elements = [
        Line2D([0], [0], color="black", linewidth=2, linestyle="-", label="Mean"),
        Line2D([0], [0], color="black", linewidth=1, linestyle=":", label="Q3"),
        Line2D([0], [0], color="black", linewidth=1, linestyle="--", label="Median"),
        Line2D([0], [0], color="black", linewidth=1, linestyle=":", label="Q1"),
    ]
    ax.legend(handles=legend_elements, loc="upper right", fontsize=12)

    short_labels = {
        "Control": "Control",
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
    ax.set_title("Within-Group Feed Overlap", fontsize=20)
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
        "--group",
        action="append",
        nargs="+",
        metavar=("NAME", "FILE"),
        help="Group name followed by TSV files for that group (can be repeated)",
    )

    args = parser.parse_args()
    assert args.group

    groups_data: dict[str, list[float]] = {}

    for group_spec in args.group:
        assert len(group_spec) >= 2

        group_name = group_spec[0]
        input_files = group_spec[1:]

        assert (
            len(input_files) > 1
        ), f"ERROR: Group '{group_name}' needs at least 2 files for overlap computation"

        jaccard_values = compute_jaccard_group_overlap(input_files)

        assert jaccard_values, f"ERROR: No data found for group '{group_name}'"

        groups_data[group_name] = jaccard_values

    png_bytes = plot_jaccard_violin(groups_data)
    sys.stdout.buffer.write(png_bytes)


if __name__ == "__main__":
    main()
