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


def load_data(input_files: list[Path], score_column: str) -> pd.DataFrame:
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
            ],
        )
        df[score_column] = pd.to_numeric(df[score_column], errors="coerce")
        df = df[df["epoch"].isin([0, 144])].copy()
        all_data.append(df)

    combined_df = pd.concat(all_data, ignore_index=True)
    print(
        f"Loaded {len(input_files)} files, {len(combined_df)} total posts at T=0 and T=144",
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


def plot_ecdf_comparison(df: pd.DataFrame, score_column: str, title: str):
    colors = sns.color_palette("colorblind")

    fig, ax = plt.subplots(figsize=(8, 6))

    df_t0 = df[df["epoch"] == 0]
    df_t144 = df[df["epoch"] == 144]

    scores_t0, cdf_t0 = compute_ecdf(df_t0[score_column].values)
    scores_t144, cdf_t144 = compute_ecdf(df_t144[score_column].values)

    ax.step(
        scores_t0,
        cdf_t0,
        where="post",
        label=r"\(T = 0\)",
        linestyle=":",
        marker="o",
    )
    ax.step(
        scores_t144,
        cdf_t144,
        where="post",
        label=r"\(T = 144\)",
        linestyle="-",
        marker="X",
    )

    ax.tick_params(axis="both", labelsize=16)
    ax.set_xlabel("Alignment Score", fontsize=16)
    ax.set_ylabel("Cumulative Proportion of Posts", fontsize=16)
    ax.set_title(title, fontsize=20)
    ax.legend(loc="lower right", fontsize=16)
    ax.grid(True, alpha=0.3, linewidth=0.5)
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.05, 1.05)

    plt.tight_layout()
    # plt.savefig(sys.stdout.buffer, format="pdf", bbox_inches="tight")
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "input_files",
        nargs="+",
        type=Path,
        help="epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf_{handle}.tsv",
    )
    parser.add_argument(
        "--scorer",
        required=True,
        choices=["haiku8", "haikua", "haikuf"],
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="Group label for plot title (default: derived from filenames)",
    )
    args = parser.parse_args()

    if args.title is None:
        title = args.input_files[0].stem.replace(
            "epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf_", ""
        )
        if len(args.input_files) > 1:
            title += f" and {len(args.input_files) - 1} more"
    else:
        title = args.title

    df = load_data(args.input_files, args.scorer)
    plot_ecdf_comparison(df, args.scorer, title)
