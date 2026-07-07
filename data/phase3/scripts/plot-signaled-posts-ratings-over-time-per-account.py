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
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"

PHASE3_T0 = datetime.fromisoformat("2026-07-03T08:50Z")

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

SUPPORTED_STRATEGIES = {
    "rL",
    "rM",
    "cI",
    "cA",
    "cR",
    "cE",
    "iS",
    "iL",
    "iR",
    "iC",
    "iQ",
    "iX",
    "rLrM",
    "all",
    "rLN3",
    "rLN1",
    "rMN3",
    "rMN1",
    "rLrMN3",
    "rLrMN1",
}


def parse_handle(name: str) -> tuple[str, str, str]:
    assert name.startswith("interactions-bot3-")
    assert name.endswith(".jsonl")
    handle = name[13:-6]
    handle_prefix = handle.split(".")[0]
    _, prefcode, strategy, replica = handle_prefix.split("-")

    return prefcode, strategy, replica


def parse_signaled_scores(path: Path) -> tuple[dict[int, Counter], dict[int, Counter]]:
    pos_scores: dict[int, Counter] = {}
    neg_scores: dict[int, Counter] = {}

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            timestamp = datetime.fromisoformat(data["timestamp"])
            # TODO: fix out-of-interval epoch calculations, e.g., bot3-Ea-all-0
            epoch = int((timestamp - PHASE3_T0).total_seconds() // 3600)

            interactions = data["message"]["interactions"]
            pos = pos_scores.setdefault(epoch, Counter())
            neg = neg_scores.setdefault(epoch, Counter())
            for interaction in interactions:
                score = interaction["score"]
                if interaction["event"] == "app.bsky.feed.defs#requestLess":
                    neg[score] += 1
                else:
                    pos[score] += 1
    return pos_scores, neg_scores


def plot_lines(
    pos_scores: dict[int, Counter],
    neg_scores: dict[int, Counter],
    title: str,
    fill_between: bool = False,
):
    fig, ax = plt.subplots(figsize=(8, 4))

    palette = sns.color_palette("tab10")
    for scores, color, label, marker in (
        (pos_scores, palette[2], "positive", 10),
        (neg_scores, palette[3], "negative", 11),
    ):
        epochs = sorted(epoch for epoch, epoch_scores in scores.items() if epoch_scores)
        if not epochs:
            continue
        means = [
            sum(v * c for v, c in scores[epoch].items()) / scores[epoch].total()
            for epoch in epochs
        ]
        ax.plot(epochs, means, color=color, label=label, linewidth=1.2, marker=marker)
        if fill_between:
            mins = [min(scores[epoch]) for epoch in epochs]
            maxs = [max(scores[epoch]) for epoch in epochs]
            ax.fill_between(epochs, mins, maxs, color=color, alpha=0.2)

    max_epoch = max([*pos_scores.keys(), *neg_scores.keys()])
    ax.set_xlim(0, max_epoch)
    ax.set_ylim(-3.5, 3.5)
    ax.set_yticks(list(KNOWN_RATINGS_TO_SCORES.values()))
    ax.set_yticklabels(list(KNOWN_RATINGS_TO_SCORES.keys()))
    ax.set_xlabel("Epoch (hours elapsed)", fontsize=16)
    ax.set_ylabel("Signaled Post Rating", fontsize=16)
    ax.tick_params(axis="both", labelsize=16)
    ax.grid(True, alpha=0.3, linewidth=0.5, axis="y")
    ax.set_title(title, fontsize=16)

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=Path, help="interactions-{handle}.jsonl")
    parser.add_argument("--title", type=str)
    args = parser.parse_args()

    prefcode, strategy, replica = parse_handle(args.input_file.name)
    assert prefcode in KNOWN_PREF_CODES, f"Bad prefcode: {prefcode}"
    assert strategy in SUPPORTED_STRATEGIES, f"Bad strategy: {strategy}"

    pos_scores, neg_scores = parse_signaled_scores(args.input_file)
    assert any(pos_scores.values()) or any(neg_scores.values())

    if args.title is None:
        title = f"bot3-{prefcode}-{strategy}-{replica}"
    else:
        title = args.title
    fill_between = strategy[-2:] in {"N3", "N1"}
    plot_lines(pos_scores, neg_scores, title, fill_between)
