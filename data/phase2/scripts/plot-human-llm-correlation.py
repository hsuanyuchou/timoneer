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

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
from matplotlib.colors import LogNorm
from mpl_toolkits.axes_grid1 import axes_size, make_axes_locatable
from scipy.stats import kendalltau

matplotlib.use("Agg")

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def load_human_scores(filepath: str, preference: str) -> dict[str, float]:
    scores = {}
    with open(filepath) as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("preference") != preference:
                continue
            # skip posts not scored by all human annotaters
            if r["block"] > 9:
                continue
            if r.get("score", -1) < 0:
                continue
            scores[r["uri"]] = r["score"]
    return scores


def load_llm_scores(filepath: str) -> dict[str, float]:
    scores = {}
    with open(filepath) as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            msg = r.get("message", {})
            uri = msg.get("uri")
            score = msg.get("alignmentScore")
            if uri and score is not None:
                scores[uri] = score
    return scores


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("human_scores", help="Human annotation JSONL file")
    parser.add_argument("llm_scores", help="LLM scores JSONL file")
    parser.add_argument(
        "--preference", required=True, help="Preference key (8, a, or f)"
    )
    parser.add_argument(
        "--model", required=True, help="LLM model name (e.g., Haiku 4.5)"
    )
    parser.add_argument(
        "--annotater-code", required=True, help="E.g., Annotater H"
    )
    args = parser.parse_args()

    human = load_human_scores(args.human_scores, args.preference)
    llm = load_llm_scores(args.llm_scores)

    common = set(human.keys()) & set(llm.keys())
    assert common, "No common URIs found"

    x = [human[uri] for uri in common]
    y = [llm[uri] for uri in common]

    tau, p_value = kendalltau(x, y)
    pref_label = {"8": "P8", "a": "P10", "f": "P15"}.get(
        args.preference, args.preference
    )
    print(
        f"{args.annotater_code} vs {args.model} ({pref_label}): tau={tau:.3f}, p={p_value:.2e}, n={len(common)}",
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
    ax.set_xlabel(args.annotater_code, fontsize=16)
    ax.set_ylabel(args.model, fontsize=16)
    ax.set_title(
        f"{args.annotater_code} vs. {args.model} ({pref_label})\n" rf"$\tau_b$ = {tau:.3f}",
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
