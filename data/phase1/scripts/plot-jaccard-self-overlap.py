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


def load_data(input_path: Path) -> pd.DataFrame:
    print(f"Loading data from {input_path.name}...", file=sys.stderr)
    df = pd.read_csv(
        input_path,
        sep="\t",
        header=None,
        names=["epoch", "timestamp", "feedContext", "post_uri"],
    )
    return df


def calculate_jaccard_index(set_a: set, set_b: set) -> float:
    if len(set_a) == 0 and len(set_b) == 0:
        return 1.0

    intersection = len(set_a & set_b)
    union = len(set_a | set_b)

    if union == 0:
        return 1.0

    jaccard_index = intersection / union

    return jaccard_index


def compute_self_overlap(df: pd.DataFrame, delta_t: int = 1) -> pd.DataFrame:
    epochs = sorted(df["epoch"].unique())
    results = []

    for i in range(len(epochs) - delta_t):
        epoch_t = epochs[i]
        epoch_t_plus_delta = epochs[i + delta_t]

        posts_t = set(df[df["epoch"] == epoch_t]["post_uri"])
        posts_t_plus_delta = set(df[df["epoch"] == epoch_t_plus_delta]["post_uri"])

        jaccard_idx = calculate_jaccard_index(posts_t, posts_t_plus_delta)
        intersection = len(posts_t & posts_t_plus_delta)
        union = len(posts_t | posts_t_plus_delta)

        results.append(
            {
                "epoch": epoch_t,
                "jaccard_index": jaccard_idx,
                "intersection_size": intersection,
                "union_size": union,
            }
        )

    result_df = pd.DataFrame(results)
    return result_df


def plot_self_overlap(
    results_dict: dict[int, pd.DataFrame], delta_t_labels: dict[int, str], title: str
):
    fig, ax = plt.subplots(figsize=(10, 6))

    colors = sns.color_palette("colorblind")

    for i, delta_t in enumerate(sorted(results_dict.keys())):
        result_df = results_dict[delta_t]

        color = colors[i]
        label = delta_t_labels.get(delta_t, rf"$\Delta t = {delta_t}$")

        ax.scatter(
            result_df["epoch"],
            result_df["jaccard_index"],
            s=10,
            color=color,
            alpha=0.3,
        )

        mean_overlap = result_df["jaccard_index"].mean()
        ax.axhline(
            mean_overlap,
            color=color,
            # linestyle="-",
            linewidth=1.5,
            # alpha=0.7,
            label=f"{label} (mean={mean_overlap:.3f})",
        )

    ax.set_xlabel("Epoch (30-minute intervals)", fontsize=16)
    ax.set_ylabel("Jaccard Index (Intersection over Union)", fontsize=16)
    ax.set_title(title, fontsize=20)
    ax.tick_params(axis="both", labelsize=14)
    ax.legend(loc="best", fontsize=11, ncol=1)
    ax.grid(True, alpha=0.3, linewidth=0.5)
    ax.set_xlim(-8, 336 + 8)
    ax.set_ylim(-0.05, 1.05)

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "input_file",
        type=Path,
        help="epoch-timestamp-feedContext-uri_*.tsv file",
    )
    parser.add_argument("--title", type=str, default="")
    args = parser.parse_args()

    assert args.input_file.exists()

    df = load_data(args.input_file)

    delta_t_values = [1, 4, 16, 64]
    delta_t_labels = {
        1: r"$\Delta t = 1$",
        4: r"$\Delta t = 4$",
        16: r"$\Delta t = 16$",
        64: r"$\Delta t = 64$",
    }
    results_dict = {}

    max_epoch = df["epoch"].max()
    assert delta_t_values[-1] < max_epoch

    for delta_t in delta_t_values:
        results_dict[delta_t] = compute_self_overlap(df, delta_t)

    assert results_dict, "No results computed"

    for delta_t in sorted(results_dict.keys()):
        mean = results_dict[delta_t]["jaccard_index"].mean()
        print(f"Δt = {delta_t}\tmean = {mean:.4f}", file=sys.stderr)

    plot_self_overlap(results_dict, delta_t_labels, args.title)
