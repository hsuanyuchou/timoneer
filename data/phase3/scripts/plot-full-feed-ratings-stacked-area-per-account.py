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
import sys
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import plotting
from constants import KNOWN_PREF_CODES, KNOWN_RATINGS_TO_SCORES, SCORE_COLORS
from util import load_scores_for_uris, parse_feeds_by_epoch, parse_handle


def plot_stacked_area(
    uris_by_epoch: dict[int, list[str]],
    scores: dict[str, int],
    target_epochs: list[int],
    title: str,
):
    epochs = sorted(target_epochs)

    ratings: dict[int, Counter] = {}
    for t in epochs:
        c = Counter({score: 0 for score in KNOWN_RATINGS_TO_SCORES.values()})
        for uri in uris_by_epoch[t]:
            if uri in scores:  # TODO: patch missing scores
                c[scores[uri]] += 1
        ratings[t] = c

    fig, ax = plt.subplots(figsize=(10, 4))

    sorted_scores = sorted(KNOWN_RATINGS_TO_SCORES.values(), reverse=True)
    counts_by_score = [[ratings[t][score] for t in epochs] for score in sorted_scores]

    ax.stackplot(
        epochs,
        *counts_by_score,
        colors=[SCORE_COLORS[score] for score in sorted_scores],
    )

    # ax.set_xscale("log")
    ax.set_xlim(epochs[0], epochs[-1])
    ax.set_xlabel("Time (day)", fontsize=14)
    xticks = [e for e in range(epochs[0], epochs[-1] + 1, 24)]
    ax.set_xticks(xticks)
    ax.set_xticklabels([f"{e // 24}" for e in xticks])
    ax.set_ylabel("Number of Posts", fontsize=14)
    ax.set_ylim(0, 30)
    ax.tick_params(axis="both", labelsize=14)
    ax.grid(True, axis="y", alpha=0.5, linewidth=0.5, zorder=0)
    ax.set_title(title, fontsize=18)

    for label, score in KNOWN_RATINGS_TO_SCORES.items():
        ax.bar(0, 0, color=SCORE_COLORS[score], label=label)
    handles, labels = ax.get_legend_handles_labels()
    # ax.legend(
    #     handles,
    #     labels,
    #     fontsize=14,
    #     loc="center left",
    #     bbox_to_anchor=(1.02, 0.5),
    # )

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=Path, help="feeds-{handle}.jsonl")
    parser.add_argument(
        "--prefcode",
        choices=sorted(KNOWN_PREF_CODES),
        help="preference to score against",
    )
    parser.add_argument("--n-epoch", type=int)
    parser.add_argument("--title", type=str)
    args = parser.parse_args()

    filename = args.input_file.name
    if filename == "feeds-public.jsonl":
        account_id, is_baseline = "public", True
    else:
        prefcode, strategy, replica = parse_handle(filename, "feeds")
        is_baseline = prefcode == "0"
        account_id = (
            f"bot3-0-{strategy}-{replica}"
            if is_baseline
            else f"bot3-{prefcode}-{strategy}-{replica}"
        )

    if is_baseline:
        assert args.prefcode is not None, "--prefcode is required for baseline feeds"
        prefcode = args.prefcode
    else:
        assert prefcode in KNOWN_PREF_CODES, f"Bad prefcode: {prefcode}"

    uris_by_epoch = parse_feeds_by_epoch(args.input_file)
    seen_uris = {uri for uris in uris_by_epoch.values() for uri in uris}

    cache_path = args.input_file.parent / "cache" / f"scores-{prefcode}.tsv"
    scores = load_scores_for_uris(cache_path, seen_uris)

    if is_baseline:
        baseline_cache_path = (
            args.input_file.parent.parent
            / "0-raw-baseline"
            / "cache-baseline"
            / f"scores-{prefcode}.tsv"
        )
        scores.update(load_scores_for_uris(baseline_cache_path, seen_uris))

    max_epoch = max(uris_by_epoch.keys())
    n_epoch = max_epoch + 1 if args.n_epoch is None else min(max_epoch, args.n_epoch)
    target_epochs = list(range(n_epoch))

    if args.title is None:
        title = f"{account_id}-gemma-{prefcode}" if is_baseline else account_id
    else:
        title = args.title
    plot_stacked_area(uris_by_epoch, scores, target_epochs, title)
