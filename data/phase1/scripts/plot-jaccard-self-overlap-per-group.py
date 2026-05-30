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
from io import BytesIO

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.lines import Line2D

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def calculate_jaccard_index(set_a: set, set_b: set) -> float:
    if len(set_a) == 0 and len(set_b) == 0:
        return 1.0

    intersection = len(set_a & set_b)
    union = len(set_a | set_b)

    if union == 0:
        return 1.0

    return intersection / union


def compute_self_overlap(input_file: str, delta_t: int) -> list[float]:
    df = pd.read_csv(
        input_file,
        sep="\t",
        names=["epoch", "timestamp", "feedContext", "uri"],
        dtype={"epoch": int, "timestamp": str, "feedContext": str, "uri": str},
    )

    epochs = sorted(df["epoch"].unique())
    jaccard_values: list[float] = []

    for i in range(len(epochs) - delta_t):
        epoch_t = epochs[i]
        epoch_t_plus_delta = epochs[i + delta_t]

        posts_t = set(df[df["epoch"] == epoch_t]["uri"].dropna())
        posts_t_plus_delta = set(df[df["epoch"] == epoch_t_plus_delta]["uri"].dropna())

        jaccard_idx = calculate_jaccard_index(posts_t, posts_t_plus_delta)
        jaccard_values.append(jaccard_idx)

    return jaccard_values


def plot_jaccard_violin(groups_data: dict[str, list[float]], delta_t: int) -> bytes:
    plot_data = []

    group_order = [
        "Public",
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

    for group_name in group_order:
        jaccard_values = groups_data[group_name]
        for value in jaccard_values:
            plot_data.append({"Group": group_name, "Jaccard Index": value})

    df = pd.DataFrame(plot_data)

    fig, ax = plt.subplots(figsize=(10, 5))

    colors = sns.color_palette("colorblind")

    color_indices = (
        [0, 0]  # Public, Control
        + [1, 1]  # request*
        + [2, 2, 2, 2]  # clickthrough*
        + [3]  # interactionSeen
        + [4, 4, 4, 4, 4]  # interaction*
    )

    group_palette = {
        group_name: colors[color_indices[i]] for i, group_name in enumerate(group_order)
    }

    sns.violinplot(
        data=df,
        x="Group",
        y="Jaccard Index",
        order=group_order,
        palette=group_palette,
        hue="Group",
        cut=0,
        inner="quart",
        fill=False,
        ax=ax,
        legend=False,
    )

    for line in ax.lines:
        x_data = line.get_xdata()
        if len(x_data) > 0:
            x_pos = int(round(float(x_data[0])))
            if 0 <= x_pos < len(group_order):
                line.set_color(colors[color_indices[x_pos]])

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
        "Public": "Public",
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
    ax.set_title(rf"Self-Overlap at $\Delta t = {delta_t}$", fontsize=20)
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
        "--delta",
        type=int,
        required=True,
        help="Time lag in epochs (e.g., 1, 4, 16, 64)",
    )
    parser.add_argument(
        "--group",
        action="append",
        nargs="+",
        metavar=("NAME", "FILE"),
        help="Group name followed by TSV files (can be repeated)",
    )

    args = parser.parse_args()
    assert args.delta > 0
    assert args.group

    groups_data: dict[str, list[float]] = {}

    for group_spec in args.group:
        assert len(group_spec) >= 2

        group_name = group_spec[0]
        input_files = group_spec[1:]

        all_jaccard_values: list[float] = []

        for input_file in input_files:
            jaccard_values = compute_self_overlap(input_file, args.delta)
            if jaccard_values:
                all_jaccard_values.extend(jaccard_values)

        if not all_jaccard_values:
            print(
                f"WARNING: No data found for group '{group_name}'",
                file=sys.stderr,
            )
            continue

        groups_data[group_name] = all_jaccard_values

    if not groups_data:
        print("ERROR: No valid groups with data", file=sys.stderr)
        sys.exit(1)

    png_bytes = plot_jaccard_violin(groups_data, args.delta)
    sys.stdout.buffer.write(png_bytes)


if __name__ == "__main__":
    main()
