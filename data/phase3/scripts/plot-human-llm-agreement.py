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
from util import load_human_annotation_scores, load_scores_for_uris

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
    elif args.collapse_2x2:
        x = [int(score > 0) for score in x]
        y = [int(score > 0) for score in y]
        levels = [0, 1]
    else:
        levels = KNOWN_SCORES

    if args.title is None:
        title = f"{args.label_human} vs. {args.label_llm} ({args.prefcode or 'pooled'})"
    else:
        title = args.title
    plot_agreement_heatmap(x, y, args.label_human, args.label_llm, title, levels)
