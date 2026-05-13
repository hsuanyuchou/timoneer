#!/usr/bin/env -S uv run --script
#
# /// script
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


def plot_violin(df: pd.DataFrame, title: str = None, max_epoch: int = None):
    fig, ax = plt.subplots(figsize=(8, 4))

    epochs = sorted(df["row_index"].unique())
    data_by_epoch = [
        df[df["row_index"] == epoch]["alignmentScore"].dropna().values
        for epoch in epochs
    ]

    n_bots = df["bot_id"].nunique()

    parts = ax.violinplot(data_by_epoch, positions=epochs, widths=1)

    palette = sns.color_palette("colorblind")
    for pc in parts["bodies"]:
        pc.set_facecolor(palette[0])
        pc.set_linewidth(5)

    parts["cmins"].set_color(palette[0])
    parts["cmins"].set_linewidth(0.5)

    parts["cmaxes"].set_color(palette[0])
    parts["cmaxes"].set_linewidth(0.5)

    parts["cbars"].set_color(palette[0])
    parts["cbars"].set_linewidth(0.5)

    means = [data.mean() for data in data_by_epoch]
    medians = [pd.Series(data).median() for data in data_by_epoch]

    ax.plot(epochs, means, color="black", linewidth=2, label="Mean", zorder=10)
    ax.plot(epochs, medians, color=palette[0], linewidth=2, label="Median", zorder=10)

    ax.set_yticks([0, 0.3, 0.5, 0.7, 0.9, 1])
    ax.set_ylim(0, 1)
    if max_epoch is not None:
        ax.set_xlim(0, max_epoch)
    ax.grid(True, alpha=0.3, linewidth=0.5, axis="y")
    ax.tick_params(axis="both", labelsize=16)
    ax.set_xlabel(r"Epoch (\# of signals sent)", fontsize=16)
    ax.set_ylabel("Alignment Score", fontsize=16)
    if title is None:
        title = rf"Alignment Score Distribution over Epoch (\(n = {n_bots}\))"
    ax.set_title(title, fontsize=20)
    ax.legend(loc="lower right", fontsize=14)

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "input_files",
        nargs="+",
        type=Path,
        help="epoch-timestamp-alignmentScore_*.tsv",
    )
    parser.add_argument(
        "--max-epoch",
        type=int,
        default=None,
        help="Maximum epoch to include (clips data to 0..max_epoch)",
    )
    parser.add_argument("--title", type=str)
    args = parser.parse_args()

    assert len(args.input_files) > 1

    df = load_data(args.input_files)

    if args.max_epoch is not None:
        df = df[df["row_index"] <= args.max_epoch]
        print(
            f"Clipped data to epochs 0-{args.max_epoch}, {len(df)} rows remaining",
            file=sys.stderr,
        )

    plot_violin(df, title=args.title, max_epoch=args.max_epoch)
