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
import numpy as np
import pandas as pd
import seaborn as sns

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"

COLUMNS = [
    "epoch",
    "timestamp",
    "reqId",
    "feedContext",
    "uri",
    "gemma8",
    "gemmaa",
    "gemmaf",
]


def load_data(input_files: list[Path], score_column: str) -> pd.DataFrame:
    all_data = []

    for input_path in input_files:
        print(f"Loading data from {input_path.name}...", file=sys.stderr)
        df = pd.read_csv(input_path, sep="\t", header=None, names=COLUMNS)
        df[score_column] = pd.to_numeric(df[score_column], errors="coerce")
        # filter out Gemma parse errors (score == -422)
        df = df[df[score_column] >= 0]
        all_data.append(df)

    combined_df = pd.concat(all_data, ignore_index=True)
    print(
        f"Loaded {len(input_files)} files, {len(combined_df)} total posts",
        file=sys.stderr,
    )
    return combined_df


def compute_ecdf(scores: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    scores_clean = scores[~np.isnan(scores)]
    scores_sorted = np.sort(scores_clean)
    n = len(scores_sorted)
    if n == 0:
        return np.array([]), np.array([])
    return scores_sorted, np.arange(1, n + 1) / n


def plot_ecdf_multi_epoch(
    df: pd.DataFrame,
    score_column: str,
    target_epochs: list[int],
    window_size: int,
    max_epoch: int,
    title: str,
):
    cmap = sns.color_palette("crest", as_cmap=True)
    fig, ax = plt.subplots(figsize=(8, 4))

    sorted_targets = sorted(target_epochs)
    color_max = max(sorted_targets)

    for t in sorted_targets:
        t_lo = t
        t_hi = min(max_epoch, t + window_size - 1)
        df_window = df[(df["epoch"] >= t_lo) & (df["epoch"] <= t_hi)]
        scores, cdf = compute_ecdf(df_window[score_column].values)
        mean_score = df_window[score_column].mean()

        if window_size == 1:
            label = r"\(T = {}\) (mean: {:.3f})".format(t, mean_score)
        else:
            label = r"\(T = {}$--${}".format(t_lo, t_hi) + r"\) (mean: {:.3f})".format(
                mean_score
            )

        color_position = t / color_max if color_max > 0 else 0
        ax.step(scores, cdf, where="post", label=label, color=cmap(color_position))

    ax.tick_params(axis="both", labelsize=16)
    ax.set_xlabel("Alignment Score", fontsize=16)
    ax.set_ylabel("Cumulative Proportion of Posts", fontsize=16)
    ax.set_title(title, fontsize=20)
    ax.legend(loc="lower right", fontsize=14)
    ax.grid(True, alpha=0.3, linewidth=0.5)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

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
        "--scorer",
        required=True,
        choices=["gemma8", "gemmaa", "gemmaf"],
    )
    parser.add_argument(
        "--epochs",
        required=True,
        type=str,
        help="Epochs to plot (e.g. --epochs 0,1008)",
    )
    parser.add_argument(
        "--window-size",
        type=int,
        default=1,
        help="Number of consecutive epochs to aggregate per curve (default: 1, no windowing)",
    )
    parser.add_argument(
        "--max-epoch",
        type=int,
        default=1008,
        help="Maximum epoch number, used to clamp window upper bound (default: 1008)",
    )
    parser.add_argument("--title", type=str, default="")

    args = parser.parse_args()

    target_epochs = [int(e.strip()) for e in args.epochs.split(",")]

    df = load_data(args.input_files, args.scorer)
    plot_ecdf_multi_epoch(
        df, args.scorer, target_epochs, args.window_size, args.max_epoch, args.title
    )
