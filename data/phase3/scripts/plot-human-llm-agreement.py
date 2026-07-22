#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "matplotlib>=3.7",
#   "seaborn>=0.12",
#   "scipy",
# ]
# ///
import argparse
import sys
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns
import style
from constants import KNOWN_PREF_CODES, KNOWN_SCORES
from scipy.stats import kendalltau
from util import load_human_annotation_scores, load_scores_for_uris


def plot_heatmap(
    x: list[int],
    y: list[int],
    label_a: str,
    label_b: str,
    title: str,
    levels: list[int],
):
    tau, p_value = kendalltau(x, y)
    accuracy = sum(a == b for a, b in zip(x, y)) / len(x)
    mae = sum(abs(a - b) for a, b in zip(x, y)) / len(x)
    print(
        f"tau_b={tau:.3f} (p={p_value:.2e}), "
        f"accuracy={accuracy:.3f}, "
        f"mae={mae:.3f}, "
        f"n={len(x)}",
        file=sys.stderr,
    )

    counts = Counter(zip(x, y))
    grid = [[counts[(a, b)] for a in levels] for b in levels]

    fig, ax = plt.subplots(figsize=(6, 5.5))

    sns.heatmap(
        grid,
        annot=True,
        fmt="d",
        cmap=sns.color_palette("mako_r", as_cmap=True),
        cbar_kws={"label": "Count"},
        xticklabels=levels,
        yticklabels=levels,
        ax=ax,
        square=True,
    )
    ax.invert_yaxis()

    ax.set_xlabel(label_a, fontsize=16)
    ax.set_ylabel(label_b, fontsize=16)
    ax.tick_params(axis="both", labelsize=14)
    ax.set_title(
        f"{title} (n = {len(x)})\n"
        rf"$\tau_b$ = {tau:.3f} ($p$ = {p_value:.2e}), "
        f"Acc = {accuracy:.3f}, "
        f"MAE = {mae:.3f}",
        fontsize=16,
    )

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "human_scores",
        type=Path,
        help="Human annotations JSONL, e.g. annotations-hychou-raw.jsonl",
    )
    parser.add_argument(
        "llm_cache_dir",
        type=Path,
        help="Live LLM score cache dir, e.g. data/phase3/0-raw/cache",
    )
    parser.add_argument(
        "llm_outgroup_cache_dir",
        type=Path,
        help="Post-hoc out-group LLM score cache dir, e.g. "
        "data/phase3/0-raw-out-group/cache-outgroup",
    )
    parser.add_argument(
        "--prefcode", help="Option to filter by preference code (e.g. E8)"
    )
    parser.add_argument("--label-human", required=True, help="e.g. Annotator H")
    parser.add_argument("--label-llm", required=True, help="e.g. Gemma")
    parser.add_argument("--title", type=str)
    parser.add_argument(
        "--3x3",
        dest="collapse_3x3",
        action="store_true",
        help="Collapse the 7-level scale to {-1, 0, 1} (dislike/neutral/like)",
    )
    args = parser.parse_args()

    if args.prefcode is not None:
        assert args.prefcode in KNOWN_PREF_CODES, f"Bad prefcode: {args.prefcode}"

    human = load_human_annotation_scores(args.human_scores, args.prefcode)
    assert human

    uris_by_prefcode: dict[str, set[str]] = {}
    for uri, prefcode in human:
        uris_by_prefcode.setdefault(prefcode, set()).add(uri)

    llm: dict[tuple[str, str], int] = {}
    for prefcode, uris in uris_by_prefcode.items():
        pref_llm = load_scores_for_uris(
            args.llm_cache_dir / f"scores-{prefcode}.tsv", uris
        )
        remaining = uris - pref_llm.keys()
        if remaining:
            outgroup = load_scores_for_uris(
                args.llm_outgroup_cache_dir / f"scores-{prefcode}.tsv", remaining
            )
            pref_llm.update(outgroup)
        for uri, score in pref_llm.items():
            llm[(uri, prefcode)] = score
    assert llm.keys() == human.keys()

    keys = sorted(human.keys())
    x = [human[k] for k in keys]
    y = [llm[k] for k in keys]

    if args.collapse_3x3:
        x = [(score > 0) - (score < 0) for score in x]
        y = [(score > 0) - (score < 0) for score in y]
        levels = [-1, 0, 1]
    else:
        levels = KNOWN_SCORES

    if args.title is None:
        title = f"{args.label_human} vs. {args.label_llm} ({args.prefcode or 'pooled'})"
    else:
        title = args.title
    plot_heatmap(x, y, args.label_human, args.label_llm, title, levels)
