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
from pathlib import Path

import matplotlib.pyplot as plt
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
}


def parse_handle(name: str) -> tuple[str, str, str]:
    assert name.startswith("interactions-bot3-")
    assert name.endswith(".jsonl")
    handle = name[13:-6]
    handle_prefix = handle.split(".")[0]
    _, prefcode, strategy, replica = handle_prefix.split("-")

    return prefcode, strategy, replica


def parse_signaled_scores(
    file_path: Path,
) -> tuple[list[list[int]], list[list[int]]]:
    pos_scores: list[list[int]] = []
    neg_scores: list[list[int]] = []

    with file_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            interactions = data["message"]["interactions"]
            pos: list[int] = []
            neg: list[int] = []
            for interaction in interactions:
                score = interaction["score"]
                if interaction["event"] == "app.bsky.feed.defs#requestLess":
                    neg.append(score)
                else:
                    pos.append(score)
            pos_scores.append(pos)
            neg_scores.append(neg)
    return pos_scores, neg_scores


def plot_lines(pos_scores: list[list[int]], neg_scores: list[list[int]], title: str):
    fig, ax = plt.subplots(figsize=(8, 4))

    palette = sns.color_palette("tab10")
    for sign, scores, color, marker in (
        ("positive", pos_scores, palette[2], 10),
        ("negative", neg_scores, palette[3], 11),
    ):
        if not any(scores):
            continue
        epochs = [
            epoch for epoch, epoch_scores in enumerate(scores) for _ in epoch_scores
        ]
        values = [value for epoch_scores in scores for value in epoch_scores]
        ax.plot(epochs, values, linewidth=1.2, marker=marker, label=sign, color=color)

    ax.set_xlim(0, max(len(pos_scores), len(neg_scores)) - 1)

    ax.set_yticks([-3, -2, -1, 0, 1, 2, 3])
    ax.set_yticklabels(
        [
            "Strongly Dislike",
            "Dislike",
            "Slightly Dislike",
            "Neutral",
            "Slightly Like",
            "Like",
            "Strongly Like",
        ]
    )
    ax.set_ylim(-3.5, 3.5)
    ax.grid(True, alpha=0.3, linewidth=0.5, axis="y")
    ax.tick_params(axis="both", labelsize=16)
    ax.set_xlabel("Epoch (hours elapsed)", fontsize=16)
    ax.set_ylabel("Signaled Post Rating", fontsize=16)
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
    assert any(pos_scores) or any(neg_scores)

    if args.title is None:
        title = f"bot3-{prefcode}-{strategy}-{replica}"
    else:
        title = args.title
    plot_lines(pos_scores, neg_scores, title)
