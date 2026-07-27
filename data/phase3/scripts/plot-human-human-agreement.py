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
from pathlib import Path

from constants import KNOWN_PREF_CODES, KNOWN_SCORES
from plotting import plot_agreement_heatmap
from util import load_human_annotation_scores

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "human_scores_x",
        type=Path,
        help="Human annotations JSONL, e.g. annotations-hychou-raw.jsonl",
    )
    parser.add_argument(
        "human_scores_y",
        type=Path,
        help="Human annotations JSONL, e.g. annotations-jinyu.jsonl",
    )
    parser.add_argument(
        "--prefcode", help="Option to filter by preference code (e.g. E8)"
    )
    parser.add_argument("--label-x", required=True, help="e.g. Annotator H")
    parser.add_argument("--label-y", required=True, help="e.g. Annotator J")
    parser.add_argument("--title", type=str)
    scale_group = parser.add_mutually_exclusive_group()
    scale_group.add_argument(
        "--3x3",
        dest="collapse_3x3",
        action="store_true",
        help="Collapse the 7-level scale to {-1, 0, 1} (dislike/neutral/like)",
    )
    scale_group.add_argument(
        "--2x2",
        dest="collapse_2x2",
        action="store_true",
        help="Collapse the 7-level scale to {0, 1} (<=0/>0)",
    )
    args = parser.parse_args()

    if args.prefcode is not None:
        assert args.prefcode in KNOWN_PREF_CODES, f"Bad prefcode: {args.prefcode}"

    x = load_human_annotation_scores(args.human_scores_x, args.prefcode)
    y = load_human_annotation_scores(args.human_scores_y, args.prefcode)
    assert x and y

    keys = sorted(x.keys() & y.keys())
    assert keys, "No overlapping (uri, preference) pairs found"

    x = [x[k] for k in keys]
    y = [y[k] for k in keys]

    if args.collapse_3x3:
        x = [(score > 0) - (score < 0) for score in x]
        y = [(score > 0) - (score < 0) for score in y]
        levels = [-1, 0, 1]
    elif args.collapse_2x2:
        x = [int(score > 0) for score in x]
        y = [int(score > 0) for score in y]
        levels = [0, 1]
    else:
        levels = KNOWN_SCORES

    if args.title is None:
        title = f"{args.label_x} vs. {args.label_y} ({args.prefcode or 'pooled'})"
    else:
        title = args.title
    plot_agreement_heatmap(x, y, args.label_x, args.label_y, title, levels)
