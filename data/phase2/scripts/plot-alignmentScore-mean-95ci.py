#!/usr/bin/env -S uv run --script
#
# /// script
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
#   "scipy>=1.11",
# ]
# ///
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def parse_bot_name(filename: str) -> str:
    stem = Path(filename).stem
    label = stem.replace("epoch-timestamp-alignmentScore_", "")
    if "." in label:
        label = label.split(".")[0]
    return label


def load_data(input_files: list[Path]) -> pd.DataFrame:
    all_data = []

    for input_path in input_files:
        bot_id = parse_bot_name(input_path.name)
        print(
            f"Loading data from {input_path.name} (bot_id: {bot_id})...",
            file=sys.stderr,
        )

        df = pd.read_csv(
            input_path,
            sep="\t",
            header=None,
            names=["_", "__", "alignmentScore"],
        )

        df["alignmentScore"] = pd.to_numeric(df["alignmentScore"], errors="coerce")
        df["row_index"] = range(len(df))
        df["bot_id"] = bot_id

        all_data.append(df[["row_index", "alignmentScore", "bot_id"]])

    combined_df = pd.concat(all_data, ignore_index=True)

    print(
        f"Loaded {len(input_files)} files, {len(combined_df)} total rows",
        file=sys.stderr,
    )

    return combined_df


def compute_mean_ci(df: pd.DataFrame, ci: float = 0.95) -> pd.DataFrame:
    grouped = df.groupby("row_index")["alignmentScore"]

    results = []
    for row_index, scores in grouped:
        scores_clean = scores.dropna()
        n = len(scores_clean)

        if n == 0:
            continue

        mean = scores_clean.mean()

        if n == 1:
            lower = upper = mean
        else:
            sem = scores_clean.sem()
            t_val = stats.t.ppf((1 + ci) / 2, df=n - 1)
            margin = t_val * sem
            lower = mean - margin
            upper = mean + margin

        results.append(
            {
                "row_index": row_index,
                "mean": mean,
                "lower": lower,
                "upper": upper,
                "n": n,
            }
        )

    return pd.DataFrame(results)


def plot_spaghetti_and_mean_ci(df: pd.DataFrame, title: str = None):
    fig, ax = plt.subplots(figsize=(8, 4))

    for bot_id, bot_data in df.groupby("bot_id"):
        bot_data_sorted = bot_data.sort_values("row_index")
        ax.plot(
            bot_data_sorted["row_index"],
            bot_data_sorted["alignmentScore"],
            alpha=0.3,
            linewidth=1,
            color="gray",
        )

    stats_df = compute_mean_ci(df)
    n_bots = df["bot_id"].nunique()

    ax.plot(
        stats_df["row_index"],
        stats_df["mean"],
        linewidth=2,
        label=r"Mean (\(n = " + f"{n_bots}" + r"\))",
        color="C0",
        marker="o",
        markersize=4,
    )
    ax.fill_between(
        stats_df["row_index"],
        stats_df["lower"],
        stats_df["upper"],
        alpha=0.3,
        color="C0",
        label=r"95\% CI",
    )

    ax.set_yticks([0, 0.3, 0.5, 0.7, 0.9, 1])
    ax.set_ylim(-0.05, 1.05)
    ax.grid(True, alpha=0.3, linewidth=0.5)
    ax.tick_params(axis="both", labelsize=16)
    ax.set_xlabel(r"Epoch (\# of signals sent)", fontsize=16)
    ax.set_ylabel("Alignment Score", fontsize=16)

    if title is None:
        title = r"Alignment Score Trajectories with Mean and 95\% CI"
    ax.set_title(title, fontsize=20)
    ax.legend(loc="lower right", fontsize=16)

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "input_files",
        nargs="+",
        type=Path,
        help="TSV files: epoch-timestamp-alignmentScore_*.tsv",
    )
    parser.add_argument(
        "--max-epoch",
        type=int,
        default=None,
        help="Maximum epoch to include (clips data to 0..max_epoch)",
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="Custom title for the plot (default: generic mean/CI title)",
    )
    args = parser.parse_args()

    df = load_data(args.input_files)

    if args.max_epoch is not None:
        df = df[df["row_index"] <= args.max_epoch]
        print(
            f"Clipped data to epochs 0-{args.max_epoch}, {len(df)} rows remaining",
            file=sys.stderr,
        )

    plot_spaghetti_and_mean_ci(df, title=args.title)
