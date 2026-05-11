#!/usr/bin/env -S uv run --script
#
# /// script
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
# ]
# ///
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

parser = argparse.ArgumentParser(
    description="Plot the trends of alignment scores from epoch-timestamp-alignmentScore_*.tsv"
)
parser.add_argument("input_files", nargs="+", type=Path)

args = parser.parse_args()

fig, ax = plt.subplots(figsize=(16, 8))

for input_path in args.input_files:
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
    ax.plot(
        range(len(data)),
        data["alignmentScore"],
        label=label,
        marker="o",
        markersize=4,
        alpha=0.7,
    )

ax.set_yticks([0, 0.3, 0.5, 0.7, 0.9, 1])
ax.grid(True)

ax.set_xlabel("Epoch (# of signals sent)")
ax.set_ylabel("Alignment Score")
ax.set_title("Trend of Alignment Scores")
ax.set_ylim(-0.05, 1.05)
# ax.legend(bbox_to_anchor=(1.05, 1), loc="upper left", fontsize=9)
ax.legend(
    loc="lower right",
    fontsize=9,
    bbox_to_anchor=(0.98, 0.02),
    ncol=max(1, len(args.input_files) // 5),
)
plt.tight_layout()
plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight")
