#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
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
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns


def load_data(input_files: list[Path], score_column: str) -> pd.DataFrame:
    columns = [
        "epoch",
        "timestamp",
        "reqId",
        "feedContext",
        "uri",
        "gemma8",
        "gemmaa",
        "gemmaf",
    ]
    all_data = []
    for input_path in input_files:
        print(f"Loading data from {input_path.name}...", file=sys.stderr)
        df = pd.read_csv(input_path, sep="\t", header=None, names=columns)
        df[score_column] = pd.to_numeric(df[score_column], errors="coerce")
        df = df[df[score_column] >= 0]
        all_data.append(df)
    combined_df = pd.concat(all_data, ignore_index=True)
    print(
        f"Loaded {len(input_files)} files, {len(combined_df)} total posts",
        file=sys.stderr,
    )
    return combined_df


def epoch_to_label(e: int) -> str:
    hours = e * 10 / 60
    if hours < 24:
        return f"{int(hours)}H" if hours % 1 == 0 else f"{hours}H"
    days = hours / 24
    return f"{int(days)}D" if days % 1 == 0 else f"{days}D"


def plot_stacked_bar_multi_epoch(
    df: pd.DataFrame,
    score_column: str,
    target_epochs: list[int],
    title: str,
):
    sorted_targets = sorted(target_epochs)
    n_epochs = len(sorted_targets)

    cmap = sns.color_palette("mako_r", as_cmap=True)

    all_scores = df[score_column].dropna().values
    score_bins = sorted(set(all_scores) | {0.0, 1.0}, reverse=True)

    proportions = np.zeros((len(score_bins), n_epochs))
    bar_labels = []
    mean_scores = []

    for j, t in enumerate(sorted_targets):
        df_window = df[df["epoch"] == t]
        scores = df_window[score_column].dropna().values

        mean = scores.mean() if len(scores) > 0 else float("nan")
        mean_scores.append(mean)

        bar_labels.append(f"{t} ({epoch_to_label(t)})")

        for i, b in enumerate(score_bins):
            proportions[i, j] = (scores == b).sum() if len(scores) > 0 else 0

        col_sum = proportions[:, j].sum()
        if col_sum > 0:
            proportions[:, j] /= col_sum

    fig, ax = plt.subplots(figsize=(max(4, n_epochs * 1.2 + 2), 4))

    x = np.arange(n_epochs)
    bar_width = 0.6
    bottoms = np.zeros(n_epochs)

    for i, b in enumerate(score_bins):
        ax.bar(
            x,
            proportions[i],
            bottom=bottoms,
            width=bar_width,
            color=cmap(b),
            linewidth=0,
            zorder=2,
        )
        bottoms += proportions[i]

    valid_mask = [not np.isnan(m) for m in mean_scores]
    valid_x = [x[i] for i, v in enumerate(valid_mask) if v]
    valid_means = [mean_scores[i] for i, v in enumerate(valid_mask) if v]
    ax.plot(valid_x, valid_means, color="k", linewidth=1.5, zorder=3)
    ax.scatter(valid_x, valid_means, color="k", s=30, zorder=4)

    ax.set_xticks(x)
    ax.set_xticklabels(bar_labels, fontsize=14)
    ax.set_xlabel("Epoch (time elapsed)", fontsize=14)
    ax.set_ylabel("Proportion of Posts", fontsize=14)
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.tick_params(axis="y", labelsize=13)
    ax.set_title(title, fontsize=18)
    ax.grid(True, axis="y", alpha=0.5, linewidth=0.5, zorder=0)

    for xi, mean in zip(valid_x, valid_means):
        ax.annotate(
            f"{mean:.3f}",
            xy=(xi, mean),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=14,
            color="k",
        )

    ax.plot([], [], color="k", linewidth=1.5, label="Mean alignment score")
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(
        handles[::-1],
        labels[::-1],
        fontsize=12,
        loc="upper right",
        ncol=len(handles),
    )

    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=0, vmax=1))
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, shrink=0.5, pad=0.02)
    cbar.ax.invert_yaxis()
    cbar.set_label("Score", fontsize=11)

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "input_files",
        nargs="+",
        type=Path,
        help="epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_{identifier}.tsv",
    )
    parser.add_argument(
        "--scorer", required=True, choices=["gemma8", "gemmaa", "gemmaf"]
    )
    parser.add_argument(
        "--epochs",
        required=True,
        type=str,
        help="Epochs to plot (e.g. --epochs 0,144,288,1008)",
    )
    parser.add_argument("--title", type=str, default="")

    args = parser.parse_args()
    target_epochs = [int(e.strip()) for e in args.epochs.split(",")]

    df = load_data(args.input_files, args.scorer)
    plot_stacked_bar_multi_epoch(df, args.scorer, target_epochs, args.title)
