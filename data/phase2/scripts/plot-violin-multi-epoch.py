#!/usr/bin/env -S uv run --script
# /// script
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
#   "numpy>=1.24",
#   "seaborn>=0.12",
# ]
# ///
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.lines import Line2D

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def load_data(
    input_files: list[Path], score_column: str, epochs: list[int]
) -> pd.DataFrame:
    all_data = []

    for input_path in input_files:
        print(f"Loading data from {input_path.name}...", file=sys.stderr)
        df = pd.read_csv(
            input_path,
            sep="\t",
            header=None,
            names=[
                "epoch",
                "timestamp",
                "reqId",
                "feedContext",
                "uri",
                "haiku8",
                "haikua",
                "haikuf",
                "opus8",
                "opusa",
                "opusf",
                "gemma8",
                "gemmaa",
                "gemmaf",
            ],
        )
        df[score_column] = pd.to_numeric(df[score_column], errors="coerce")
        df = df[df["epoch"].isin(epochs)].copy()
        all_data.append(df)

    combined_df = pd.concat(all_data, ignore_index=True)
    print(
        f"Loaded {len(input_files)} files, {len(combined_df)} total posts at epochs {epochs}",
        file=sys.stderr,
    )

    return combined_df


def plot_violin_multi_epoch(
    df: pd.DataFrame, score_column: str, epochs: list[int], title: str
):
    cmap = sns.color_palette("crest", as_cmap=True)

    fig, ax = plt.subplots(figsize=(10, 5))

    max_epoch = max(epochs)
    sorted_epochs = sorted(epochs)

    plot_data = []
    for epoch in sorted_epochs:
        df_epoch = df[df["epoch"] == epoch]
        scores = df_epoch[score_column].dropna()
        for score in scores:
            plot_data.append({"Epoch": f"T={epoch}", "Alignment Score": score})

    plot_df = pd.DataFrame(plot_data)

    epoch_labels = [f"T={epoch}" for epoch in sorted_epochs]

    sns.violinplot(
        data=plot_df,
        x="Epoch",
        y="Alignment Score",
        order=epoch_labels,
        cut=0,
        inner=None,
        fill=True,
        ax=ax,
    )

    collections = [c for c in ax.collections if hasattr(c, "get_paths")]

    for i, epoch in enumerate(sorted_epochs):
        if i < len(collections):
            color_position = epoch / max_epoch
            color = cmap(color_position)
            collections[i].set_facecolor(color)
            collections[i].set_edgecolor(color)

    line_half_width = 0.5
    for i, epoch in enumerate(sorted_epochs):
        epoch_label = f"T={epoch}"
        group_data = plot_df[plot_df["Epoch"] == epoch_label]["Alignment Score"]
        if len(group_data) > 0:
            mean_val = group_data.mean()
            color_position = epoch / max_epoch
            color = cmap(color_position)
            ax.plot(
                [i - line_half_width, i + line_half_width],
                [mean_val, mean_val],
                color=color,
                linewidth=2,
                # linestyle="-",
                zorder=10,
            )

    legend_elements = [
        Line2D([0], [0], color="black", linewidth=2, linestyle="-", label="Mean"),
    ]
    ax.legend(handles=legend_elements, loc="upper left", fontsize=14)

    ax.set_xlabel("Epoch", fontsize=16)
    ax.set_ylabel("Alignment Score", fontsize=16)
    ax.set_title(title, fontsize=20)
    ax.set_ylim(0, 1)
    ax.tick_params(axis="both", labelsize=14)
    ax.grid(True, alpha=0.3, linewidth=0.5, axis="y")

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Plot violin plots for multiple epochs to visualize alignment score distributions over time"
    )
    parser.add_argument(
        "input_files",
        nargs="+",
        type=Path,
        help="epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf-opus8-opusa-opusf-gemma8-gemmaa-gemmaf_{handle}.tsv",
    )
    parser.add_argument(
        "--scorer",
        required=True,
        choices=[
            "haiku8",
            "haikua",
            "haikuf",
            "opus8",
            "opusa",
            "opusf",
            "gemma8",
            "gemmaa",
            "gemmaf",
        ],
    )
    parser.add_argument(
        "--epochs",
        required=True,
        type=str,
        help="Comma-separated list of epochs to plot (e.g., --epochs 0,9,18,36,72,144)",
    )
    parser.add_argument(
        "--title",
        type=str,
        default="",
    )
    args = parser.parse_args()

    epochs = [int(e.strip()) for e in args.epochs.split(",")]

    df = load_data(args.input_files, args.scorer, epochs)
    plot_violin_multi_epoch(df, args.scorer, epochs, args.title)
