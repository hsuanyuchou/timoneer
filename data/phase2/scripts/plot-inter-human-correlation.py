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

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
from matplotlib.colors import LogNorm
from mpl_toolkits.axes_grid1 import axes_size, make_axes_locatable
from scipy.stats import kendalltau


def load_human_scores(
    filepath: str, preference: str | None
) -> dict[tuple[str, str], float]:
    scores = {}
    with open(filepath) as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            pref = r["preference"]
            if preference is not None and pref != preference:
                continue
            if r["score"] < 0:
                continue
            scores[(r["uri"], pref)] = r["score"]
    return scores


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scores_hychou", help="scores_hychou.jsonl")
    parser.add_argument("scores_jinyu", help="scores_jinyu.jsonl")
    parser.add_argument(
        "--preference",
        choices=["8", "a", "f"],
        default=None,
        help="Preference key (8, a, or f); omit for overall correlation",
    )
    parser.add_argument("--annotater-code-x", required=True, help="E.g., Annotater H")
    parser.add_argument("--annotater-code-y", required=True, help="E.g., Annotater J")
    args = parser.parse_args()

    hychou = load_human_scores(args.scores_hychou, args.preference)
    jinyu = load_human_scores(args.scores_jinyu, args.preference)

    common = set(hychou.keys()) & set(jinyu.keys())
    assert common, "No common (URI, preference) pairs found"

    x = [hychou[key] for key in common]
    y = [jinyu[key] for key in common]

    tau, p_value = kendalltau(x, y)
    if args.preference is None:
        pref_label = "All"
    else:
        pref_label = {"8": "P8", "a": "P10", "f": "P15"}.get(args.preference)
    print(
        f"{args.annotater_code_x} vs {args.annotater_code_y} ({pref_label}): tau={tau:.3f}, p={p_value:.2e}, n={len(common)}",
        file=sys.stderr,
    )

    fig, ax = plt.subplots(figsize=(5, 5))

    point_counts = Counter(zip(x, y))
    counts = [point_counts[(xi, yi)] for xi, yi in zip(x, y)]

    scatter = ax.scatter(
        x,
        y,
        s=100,
        c=counts,
        cmap=sns.color_palette("mako_r", as_cmap=True),
        norm=LogNorm(vmin=1, vmax=None),
        zorder=2,
    )

    ax.plot([0, 1], [0, 1], "k:", zorder=0)

    ax.tick_params(axis="both", labelsize=16)
    ax.set_xlabel(args.annotater_code_x, fontsize=16)
    ax.set_ylabel(args.annotater_code_y, fontsize=16)
    ax.set_title(
        f"{args.annotater_code_x} vs. {args.annotater_code_y} ({pref_label})\n" rf"$\tau_b$ = {tau:.3f}",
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
