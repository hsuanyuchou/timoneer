#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "matplotlib",
#   "scipy",
#   "seaborn",
# ]
# ///
import argparse
import json
import sys
from collections import Counter
from typing import Dict

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import seaborn as sns
from matplotlib.colors import LogNorm
from mpl_toolkits.axes_grid1 import axes_size, make_axes_locatable
from scipy.stats import kendalltau

matplotlib.use("Agg")

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def load_scores(filepath: str) -> Dict[str, float]:
    scores = {}
    with open(filepath, "r") as f:
        for line in f:
            if not line.strip():
                continue
            record = json.loads(line)
            message = record.get("message", {})
            uri = message.get("uri")
            score = message.get("alignmentScore")
            if uri and score is not None:
                scores[uri] = score
    return scores


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scores_a", help="First JSONL scores file")
    parser.add_argument("scores_b", help="Second JSONL scores file")
    parser.add_argument(
        "--model-a",
        required=True,
        help="Name of model A (e.g., Haiku)",
    )
    parser.add_argument(
        "--model-b",
        required=True,
        help="Name of model B (e.g., Opus)",
    )
    parser.add_argument(
        "--preference",
        required=True,
        help="Preference label (e.g., P8)",
    )
    args = parser.parse_args()

    scores_a = load_scores(args.scores_a)
    scores_b = load_scores(args.scores_b)

    common_uris = set(scores_a.keys()) & set(scores_b.keys())

    assert common_uris

    x = [scores_a[uri] for uri in common_uris]
    y = [scores_b[uri] for uri in common_uris]

    tau, p_value = kendalltau(x, y)
    print(
        f"{args.model_a} vs {args.model_b} ({args.preference}): tau={tau:.3f}, p={p_value:.2e}, n={len(common_uris)}",
        file=sys.stderr,
    )

    fig, ax = plt.subplots(figsize=(5, 5))

    points = list(zip(x, y))
    point_counts = Counter(points)
    counts = [point_counts[(xi, yi)] for xi, yi in zip(x, y)]

    scatter = ax.scatter(
        x,
        y,
        s=100,
        c=counts,
        cmap=sns.color_palette("crest", as_cmap=True),
        norm=LogNorm(vmin=1, vmax=None),
        edgecolors="k",
        zorder=2,
    )

    ax.plot([0, 1], [0, 1], "k:", zorder=0)

    ax.tick_params(axis="both", labelsize=16)
    ax.set_xlabel(args.model_a, fontsize=16)
    ax.set_ylabel(args.model_b, fontsize=16)
    ax.set_title(
        f"{args.model_a} vs. {args.model_b} ({args.preference})\n"
        rf"$\tau$ = {tau:.3f}",
        fontsize=20,
    )
    ax.set_xlim(-0.025, 1.025)
    ax.set_ylim(-0.025, 1.025)
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_aspect("equal")

    divider = make_axes_locatable(ax)
    width = axes_size.AxesY(ax, aspect=1.0 / 20)
    pad = axes_size.Fraction(0.5, width)
    cax = divider.append_axes("right", size=width, pad=pad)

    cbar = plt.colorbar(
        scatter, cax=cax, format=ticker.FuncFormatter(lambda x, pos: f"{int(x)}")
    )
    cbar.ax.tick_params(labelsize=16)
    cbar.set_label("Count", fontsize=16)

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)
    plt.close()


if __name__ == "__main__":
    main()
