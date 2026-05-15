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


def compute_jaccard_group_overlap(input_files: list[str]) -> list[float]:
    epoch_uris: dict[int, list[set[str]]] = defaultdict(list)

    for file_path in input_files:
        df = pd.read_csv(
            file_path,
            sep="\t",
            names=["epoch", "timestamp", "feedContext", "uri"],
            dtype={"epoch": int, "timestamp": str, "feedContext": str, "uri": str},
        )

        for epoch, group in df.groupby("epoch"):
            uris = set(group["uri"].dropna())
            epoch_uris[epoch].append(uris)

    jaccard_values: list[float] = []

    for epoch in sorted(epoch_uris.keys()):
        uri_sets = epoch_uris[epoch]
        if not uri_sets:
            continue

        intersection = set.intersection(*uri_sets)
        union = set.union(*uri_sets)

        if len(union) == 0:
            jaccard_index = 0.0
        else:
            jaccard_index = len(intersection) / len(union)

        jaccard_values.append(jaccard_index)

    return jaccard_values


def plot_jaccard_violin(groups_data: dict[str, list[float]]) -> bytes:
    plot_data_control = []
    plot_data_split = []

    control_values = groups_data.get("Control", [])
    for value in control_values:
        plot_data_control.append({"Group": "Control", "Jaccard Index": value})

    for group_name, jaccard_values in groups_data.items():
        if group_name == "Control":
            continue

        for value in control_values:
            plot_data_split.append(
                {"Group": group_name, "Jaccard Index": value, "Type": "Control"}
            )
        for value in jaccard_values:
            plot_data_split.append(
                {"Group": group_name, "Jaccard Index": value, "Type": "Signal"}
            )

    df_control = pd.DataFrame(plot_data_control)
    df_split = pd.DataFrame(plot_data_split)

    group_order_split = [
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

    group_order_split = [g for g in group_order_split if g in groups_data]

    fig, ax = plt.subplots(figsize=(10, 5))

    colors = sns.color_palette("colorblind")

    assert len(df_control) > 0
    sns.violinplot(
        data=df_control,
        x="Group",
        y="Jaccard Index",
        order=["Control"],
        cut=0,
        inner="quart",
        fill=False,
        color=colors[0],
        ax=ax,
    )

    df_split_shifted = df_split.copy()
    df_split_shifted["Position"] = df_split_shifted["Group"].map(
        {g: i + 1 for i, g in enumerate(group_order_split)}
    )

    sns.violinplot(
        data=df_split,
        x="Group",
        y="Jaccard Index",
        hue="Type",
        order=group_order_split,
        hue_order=["Control", "Signal"],
        cut=0,
        inner="quart",
        fill=False,
        split=True,
        gap=0.5,
        ax=ax,
    )

    group_order = ["Control"] + group_order_split

    # Collections: first is Control (1 poly), then split violins (2 polys each)
    collections = [c for c in ax.collections if hasattr(c, "get_paths")]

    color_indices = (
        [0]  # Control
        + [1, 1]  # request*,
        + [2, 2, 2, 2]  # clickthrough*
        + [3]  # interactionSeen
        + [4, 4, 4, 4, 4]  # interaction*
    )

    for i, group_name in enumerate(group_order_split):
        left_idx = 1 + i * 2  # +1 to skip Control violin
        right_idx = 1 + i * 2 + 1

        if left_idx < len(collections):
            collections[left_idx].set_edgecolor(colors[0])
        if right_idx < len(collections):
            color_idx = color_indices[i + 1]
            collections[right_idx].set_edgecolor(colors[color_idx])

    lines = [line for line in ax.lines]

    for j in range(3):
        if j < len(lines):
            lines[j].set_color(colors[0])
    for i, group_name in enumerate(group_order_split):
        line_start = 3 + i * 6  # +3 to skip Control lines
        color_idx = color_indices[i + 1]

        for j in range(3):
            line_idx = line_start + j
            if line_idx < len(lines):
                lines[line_idx].set_color(colors[0])
        for j in range(3, 6):
            line_idx = line_start + j
            if line_idx < len(lines):
                lines[line_idx].set_color(colors[color_idx])

    line_half_width = 0.075
    control_mean = df_control["Jaccard Index"].mean()
    ax.plot(
        [0 - line_half_width, 0 + line_half_width],
        [control_mean, control_mean],
        color=colors[0],
        linewidth=2,
        linestyle="-",
        zorder=10,
    )
    for i, group_name in enumerate(group_order_split):
        position = i + 1  # +1 because Control is at position 0
        color_idx = color_indices[i + 1]

        control_data = df_split[
            (df_split["Group"] == group_name) & (df_split["Type"] == "Control")
        ]["Jaccard Index"]
        signal_data = df_split[
            (df_split["Group"] == group_name) & (df_split["Type"] == "Signal")
        ]["Jaccard Index"]

        if len(control_data) > 0:
            control_mean = control_data.mean()
            ax.plot(
                [position - line_half_width, position + line_half_width],
                [control_mean, control_mean],
                color=colors[0],
                linewidth=2,
                linestyle="-",
                zorder=10,
            )

        if len(signal_data) > 0:
            signal_mean = signal_data.mean()
            ax.plot(
                [position - line_half_width, position + line_half_width],
                [signal_mean, signal_mean],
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
    ax.set_title("Within-Group Feed Overlap by Signal Type", fontsize=20)
    ax.set_ylim(-0.05, 0.65)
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

        if len(input_files) < 2:
            print(
                f"ERROR: Group '{group_name}' needs at least 2 files for overlap computation",
                file=sys.stderr,
            )
            sys.exit(1)

        jaccard_values = compute_jaccard_group_overlap(input_files)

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
