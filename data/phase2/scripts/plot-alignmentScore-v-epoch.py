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

parser = argparse.ArgumentParser(
    description="Plot the trends of alignment scores from epoch-timestamp-alignmentScore_*.tsv"
)
parser.add_argument("input_files", nargs="+", type=Path)
parser.add_argument("--max-epoch", type=int, help="Maximum epoch to display (optional)")
parser.add_argument("--title", type=str, help="Plot title")

args = parser.parse_args()

fig, ax = plt.subplots(figsize=(8, 4))

palette = sns.color_palette("colorblind")

for idx, input_path in enumerate(args.input_files):
    filename = Path(input_path).stem

    print(f"Loading data from {input_path}...", file=sys.stderr)
    data = pd.read_csv(
        input_path,
        sep="\t",
        header=None,
        names=["_", "__", "alignmentScore"],
    )

    label = filename.replace("epoch-timestamp-alignmentScore_", "").replace(
        ".taipei.hsuanyuchou.net", ""
    )

    plot_data = data
    if args.max_epoch is not None:
        plot_data = data.iloc[: args.max_epoch + 1]

    ax.plot(
        range(len(plot_data)),
        plot_data["alignmentScore"],
        label=label,
        marker="o",
        markersize=4,
        alpha=0.7,
        color=palette[idx % len(palette)],
        linewidth=2,
    )

ax.set_yticks([0, 0.3, 0.5, 0.7, 0.9, 1])
ax.grid(True, alpha=0.3, linewidth=0.5, axis="y")

ax.tick_params(axis="both", labelsize=16)
ax.set_xlabel(r"Epoch (\# of signals sent)", fontsize=16)
ax.set_ylabel("Alignment Score", fontsize=16)
ax.set_title(args.title if args.title else "Trend of Alignment Scores", fontsize=20)
ax.set_ylim(0, 1)
if args.max_epoch is not None:
    ax.set_xlim(0, args.max_epoch)
if len(args.input_files) > 1:
    ax.legend(loc="lower right", fontsize=14)
plt.tight_layout()
plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight")
