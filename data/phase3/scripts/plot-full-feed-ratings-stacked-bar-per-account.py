#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "matplotlib>=3.7",
#   "seaborn>=0.12",
# ]
# ///
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"

KNOWN_PREF_CODES = {
    "E0",
    "E8",
    "Ea",
    "Ef",
    "P0b",
    "P0e",
    "P1b",
    "P1e",
    "P2b",
    "P2e",
    "P3b",
    "P3e",
}

KNOWN_RATINGS_TO_SCORES = {
    "Strongly Dislike": -3,
    "Dislike": -2,
    "Slightly Dislike": -1,
    "Neutral": 0,
    "Slightly Like": 1,
    "Like": 2,
    "Strongly Like": 3,
}


C_GREEN = sns.color_palette("colorblind").as_hex()[2]
C_RED = sns.color_palette("colorblind").as_hex()[3]
CP_NEG = sns.color_palette(f"light:{C_RED}", as_cmap=True)
CP_POS = sns.color_palette(f"light:{C_GREEN}", as_cmap=True)

SCORE_COLORS = {
    -3: CP_NEG(3 / 3),
    -2: CP_NEG(2 / 3),
    -1: CP_NEG(1 / 3),
    0: "#eee",
    1: CP_POS(1 / 3),
    2: CP_POS(2 / 3),
    3: CP_POS(3 / 3),
}
# TODO: add a function to get color from [-3, 3]


def parse_handle(name: str) -> tuple[str, str, str]:
    assert name.startswith("feeds-bot3-")
    assert name.endswith(".jsonl")
    handle = name[6:-6]
    handle_prefix = handle.split(".")[0]
    _, prefcode, strategy, replica = handle_prefix.split("-")

    return prefcode, strategy, replica


def parse_feeds_by_epoch(path: Path) -> dict[int, list[str]]:
    uris_by_epoch: dict[int, list[str]] = {}
    with path.open("r", encoding="utf-8") as f:
        for epoch, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            feed = data["message"]["hydratedFeed"]["feed"]
            uris_by_epoch[epoch] = [item["post"]["uri"] for item in feed]
    return uris_by_epoch


def load_scores_for_uris(cache_path: Path, uris: set[str]) -> dict[str, int]:
    scores: dict[str, int] = {}
    with cache_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            uri, score = line.split("\t")
            if uri in uris:
                scores[uri] = int(score)
    return scores


def epoch_to_label(e: int) -> str:
    hours = e
    if hours < 24:
        return f"{hours}H"
    days = hours / 24
    return f"{int(days)}D" if days % 1 == 0 else f"{days}D"


def plot_stacked_bar(
    uris_by_epoch: dict[int, list[str]],
    scores: dict[str, int],
    target_epochs: list[int],
    title: str,
):
    sorted_targets = sorted(target_epochs)
    n_epochs = len(sorted_targets)

    ratings: dict[int, Counter] = {}
    for t in sorted_targets:
        counter = Counter()
        for uri in uris_by_epoch.get(t, []):
            score = scores.get(uri)
            if score is not None:
                counter[score] += 1
        ratings[t] = counter

    fig, ax = plt.subplots(figsize=(max(4, n_epochs * 1.2 + 2), 4))

    x = list(range(n_epochs))
    bar_width = 0.6
    bottoms = [0.0] * n_epochs
    bar_labels = [f"{t} ({epoch_to_label(t)})" for t in sorted_targets]
    means = [
        (
            sum(v * c for v, c in ratings[t].items()) / ratings[t].total()
            if ratings[t].total()
            else float("nan")
        )
        for t in sorted_targets
    ]

    for score in sorted(KNOWN_RATINGS_TO_SCORES.values(), reverse=True):
        proportions = [
            ratings[t].get(score, 0) / ratings[t].total() if ratings[t].total() else 0.0
            for t in sorted_targets
        ]
        ax.bar(
            x,
            proportions,
            bottom=bottoms,
            width=bar_width,
            color=SCORE_COLORS[score],
            linewidth=0,
            zorder=2,
        )
        bottoms = [b + p for b, p in zip(bottoms, proportions)]

    valid_x = [xi for xi, m in zip(x, means) if m == m]
    valid_means = [m for m in means if m == m]
    ax.plot(valid_x, valid_means, color="k", linewidth=1.5, zorder=3)
    ax.scatter(valid_x, valid_means, color="k", s=30, zorder=4)
    for xi, m in zip(valid_x, valid_means):
        ax.annotate(
            f"{m:.2f}",
            xy=(xi, m),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=14,
            color="k",
        )

    ax.set_xticks(x)
    ax.set_xticklabels(bar_labels, fontsize=14)
    ax.set_xlabel("Epoch (hours elapsed)", fontsize=14)
    ax.set_ylabel("Proportion of Feed", fontsize=14)
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.tick_params(axis="y", labelsize=13)
    ax.grid(True, axis="y", alpha=0.5, linewidth=0.5, zorder=0)
    ax.set_title(title, fontsize=18)

    ax.plot([], [], color="k", linewidth=1.5, label="Mean rating")
    for label, score in KNOWN_RATINGS_TO_SCORES.items():
        ax.bar(0, 0, color=SCORE_COLORS[score], label=label)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(
        handles,
        labels,
        fontsize=10,
        loc="center left",
        bbox_to_anchor=(1.02, 0.5),
    )

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=Path, help="feeds-{handle}.jsonl")
    parser.add_argument("--epochs", type=str, default="0,12,24")
    parser.add_argument("--title", type=str)
    args = parser.parse_args()

    prefcode, strategy, replica = parse_handle(args.input_file.name)
    assert prefcode in KNOWN_PREF_CODES, f"Bad prefcode: {prefcode}"

    uris_by_epoch = parse_feeds_by_epoch(args.input_file)
    seen_uris = {uri for uris in uris_by_epoch.values() for uri in uris}

    cache_path = args.input_file.parent / "cache" / f"scores-{prefcode}.tsv"
    scores = load_scores_for_uris(cache_path, seen_uris)

    target_epochs = [int(e.strip()) for e in args.epochs.split(",")]

    if args.title is None:
        title = f"bot3-{prefcode}-{strategy}-{replica}"
    else:
        title = args.title
    plot_stacked_bar(uris_by_epoch, scores, target_epochs, title)
