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


def compute_ecdf(scores: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    scores_clean = scores[~np.isnan(scores)]
    scores_sorted = np.sort(scores_clean)
    n = len(scores_sorted)

    if n == 0:
        return np.array([]), np.array([])

    y = np.arange(1, n + 1) / n

    return scores_sorted, y


def plot_ecdf_multi_epoch(
    df: pd.DataFrame, score_column: str, epochs: list[int], title: str
):
    cmap = sns.color_palette("crest", as_cmap=True)

    fig, ax = plt.subplots(figsize=(8, 4))

    max_epoch = max(epochs)
    sorted_epochs = sorted(epochs)

    for idx, epoch in enumerate(sorted_epochs):
        df_epoch = df[df["epoch"] == epoch]
        scores, cdf = compute_ecdf(df_epoch[score_column].values)
        mean_score = df_epoch[score_column].mean()

        color_position = epoch / max_epoch

        ax.step(
            scores,
            cdf,
            where="post",
            label=r"\(T = {}\) (mean: {:.3f})".format(epoch, mean_score),
            color=cmap(color_position),
        )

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
    parser = argparse.ArgumentParser(
        description="Plot ECDF curves for multiple epochs to visualize alignment score evolution over time"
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
    plot_ecdf_multi_epoch(df, args.scorer, epochs, args.title)
