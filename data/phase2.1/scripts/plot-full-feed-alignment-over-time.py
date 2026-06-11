#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
#   "seaborn>=0.12",
# ]
# ///
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def load_condition(files: list[Path], score_column: str) -> pd.DataFrame:
    all_data = []
    for f in files:
        df = pd.read_csv(
            f,
            sep="\t",
            header=None,
            names=[
                "epoch",
                "timestamp",
                "reqId",
                "feedContext",
                "uri",
                "gemma8",
                "gemmaa",
                "gemmaf",
            ],
        )
        df[score_column] = pd.to_numeric(df[score_column], errors="coerce")
        df = df[df[score_column] >= 0][["epoch", score_column]]
        all_data.append(df)
    return pd.concat(all_data, ignore_index=True)


def plot(
    conditions: list[tuple[str, pd.DataFrame]],
    score_column: str,
    title: str,
    max_epoch: int,
):
    palette = sns.color_palette("colorblind", n_colors=len(conditions))
    fig, ax = plt.subplots(figsize=(10, 4))

    for (label, df), color in zip(conditions, palette):
        agg = (
            df.groupby("epoch")[score_column].mean().reset_index().sort_values("epoch")
        )
        early = agg[agg["epoch"] <= 100]
        late = agg[agg["epoch"] > 100]
        ax.plot(
            early["epoch"] + 1,
            early[score_column],
            color=color,
            linewidth=1.5,
            label=label,
        )
        ax.scatter(late["epoch"] + 1, late[score_column], color=color, s=4)

    ax.set_yticks([0, 0.3, 0.5, 0.7, 0.9, 1])
    ax.set_ylim(0, 1)
    ax.set_xscale("log")
    ax.set_xlim(1, max_epoch + 1)
    ax.grid(True, alpha=0.3, linewidth=0.5, axis="y")
    ax.tick_params(axis="both", labelsize=16)
    ax.set_xlabel(r"Epoch (\# of signals sent)", fontsize=16)
    ax.set_ylabel("Mean Alignment Score", fontsize=16)
    ax.set_title(title, fontsize=20)
    ax.legend(loc="upper center", ncol=6, fontsize=13)

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Plot mean full-feed alignment over epoch for multiple conditions"
    )
    parser.add_argument(
        "--scorer",
        required=True,
        choices=["gemma8", "gemmaa", "gemmaf"],
    )
    parser.add_argument(
        "--condition",
        metavar=("LABEL", "FILE"),
        nargs="+",
        action="append",
        required=True,
        help="--condition LABEL file1.tsv [file2.tsv ...]  (repeat for each condition)",
    )
    parser.add_argument("--max-epoch", type=int, default=1008)
    parser.add_argument("--title", type=str, default="")

    args = parser.parse_args()

    conditions = []
    for group in args.condition:
        label = group[0]
        files = [Path(p) for p in group[1:]]
        assert files, f"No files given for condition {label!r}"
        df = load_condition(files, args.scorer)
        conditions.append((label, df))

    plot(conditions, args.scorer, args.title, args.max_epoch)
