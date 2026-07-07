#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "matplotlib>=3.7",
# ]
# ///
import argparse
import json
import sys
from pathlib import Path, PurePath

import matplotlib.pyplot as plt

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

KNOWN_STRATEGIES_WITH_ARGMAX = {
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
    "rMN1",
    "rMN3",
    "rLrMN1",
    "rLrMN3",
}


def parse_handle(name: str) -> tuple[str, str, str]:
    assert name.startswith("interactions-bot3-")
    assert name.endswith(".jsonl")
    handle = name[13:-6]
    handle_prefix = handle.split(".")[0]
    _, prefcode, strategy, replica = handle_prefix.split("-")

    return prefcode, strategy, replica


def parse_interaction_scores(file_path: Path) -> list[int]:
    scores = []
    with file_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            interactions = data["message"].get("interactions", [])
            epoch_scores = [e["score"] for e in interactions if "score" in e]
            if not epoch_scores:
                continue
            scores.append(max(epoch_scores))
    return scores


def plot_line(scores: list[int], title: str):
    fig, ax = plt.subplots(figsize=(8, 4))

    epochs = list(range(len(scores)))
    ax.plot(epochs, scores, linewidth=1.2, marker=".")

    ax.set_xlim(0, max(epochs))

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
    ax.set_ylabel("Best-of-Feed Alignment", fontsize=16)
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
    assert strategy in KNOWN_STRATEGIES_WITH_ARGMAX, f"Bad strategy: {strategy}"

    scores: list[int] = parse_interaction_scores(args.input_file)
    assert scores

    if args.title is None:
        title = f"bot3-{prefcode}-{strategy}-{replica}"
    else:
        title = args.title
    plot_line(scores, title)
