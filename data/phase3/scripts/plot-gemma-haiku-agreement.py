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
from util import load_sampled_uris_by_prefcode, load_scores_for_uris

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "sampled_uris",
        type=Path,
        help="Sampled URIs TSV, e.g. data/annotate-phase3/epoch72-12prefs-uris.tsv",
    )
    parser.add_argument(
        "gemma_cache_dir",
        type=Path,
        help="In-loop Gemma score cache dir, e.g. data/phase3/0-raw/cache",
    )
    parser.add_argument(
        "gemma_outgroup_cache_dir",
        type=Path,
        help="Post-hoc out-group Gemma score cache dir, e.g. "
        "data/phase3/0-raw-out-group/cache-outgroup",
    )
    parser.add_argument(
        "haiku_cache_dir",
        type=Path,
        help="Sampled Haiku score cache dir, e.g. data/phase3/0-raw-sampled-haiku/cache-sampled-haiku",
    )
    parser.add_argument(
        "--prefcode", help="Option to filter by preference code (e.g. E8)"
    )
    parser.add_argument("--label-x", default="Gemma")
    parser.add_argument("--label-y", default="Haiku")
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

    uris_by_prefcode = load_sampled_uris_by_prefcode(args.sampled_uris)
    prefcodes = (
        [args.prefcode] if args.prefcode is not None else sorted(KNOWN_PREF_CODES)
    )

    gemma: dict[tuple[str, str], int] = {}
    haiku: dict[tuple[str, str], int] = {}
    for prefcode in prefcodes:
        haiku_uris = uris_by_prefcode[prefcode]
        pref_gemma = load_scores_for_uris(
            args.gemma_cache_dir / f"scores-{prefcode}.tsv", haiku_uris
        )
        remaining = haiku_uris - pref_gemma.keys()
        if remaining:
            outgroup = load_scores_for_uris(
                args.gemma_outgroup_cache_dir / f"scores-{prefcode}.tsv", remaining
            )
            pref_gemma.update(outgroup)
        pref_haiku = load_scores_for_uris(
            args.haiku_cache_dir / f"scores-{prefcode}.tsv", haiku_uris
        )
        common = haiku_uris & pref_gemma.keys() & pref_haiku.keys()
        for uri in common:
            gemma[(uri, prefcode)] = pref_gemma[uri]
            haiku[(uri, prefcode)] = pref_haiku[uri]

    assert gemma.keys() == haiku.keys()
    assert gemma, "No overlapping URIs found"

    keys = sorted(gemma.keys())
    x = [gemma[k] for k in keys]
    y = [haiku[k] for k in keys]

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
