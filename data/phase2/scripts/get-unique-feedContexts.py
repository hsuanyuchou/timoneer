#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

"""
Extract unique feedContext values from (_, _, feedContext, _) TSV files.

Usage:
    get-unique-feedContexts.py [--intersection] FILE [FILE ...]
    get-unique-feedContexts.py *_public.tsv
    get-unique-feedContexts.py --intersection *_bot-0-rM-*.*.tsv
"""

import argparse
import sys
from pathlib import Path


def get_unique_feedcontexts(tsv_path: Path) -> set[str]:
    """Read TSV and extract unique feedContext values."""
    if not tsv_path.exists():
        print(f"Error: File not found: {tsv_path}", file=sys.stderr)
        sys.exit(1)

    feedcontexts = set()

    with open(tsv_path, "r") as f:
        for line_num, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line:
                continue

            parts = line.split("\t")
            if len(parts) < 3:
                print(
                    f"Warning: {tsv_path} line {line_num} has fewer than 3 columns, skipping",
                    file=sys.stderr,
                )
                continue

            feedcontext = parts[2]  # 3rd column: feedContext
            if feedcontext:  # Only add non-empty values
                feedcontexts.add(feedcontext)

    return feedcontexts


def main():
    parser = argparse.ArgumentParser(
        description="Extract unique feedContext values from (_, _, feedContext, _) TSV files.",
    )
    parser.add_argument(
        "files",
        nargs="+",
        metavar="FILE",
        help="TSV file(s) to process",
    )
    parser.add_argument(
        "--intersection",
        action="store_true",
        help="Show intersection elements in bold, union elements normally",
    )

    args = parser.parse_args()
    use_intersection = args.intersection
    paths = [Path(p) for p in args.files]

    all_sets = []
    for path in paths:
        feedcontexts = get_unique_feedcontexts(path)
        all_sets.append(feedcontexts)

    intersection = all_sets[0]
    for feedcontext_set in all_sets[1:]:
        intersection = intersection.intersection(feedcontext_set)

    union = set()
    for feedcontext_set in all_sets:
        union.update(feedcontext_set)

    for fc in sorted(union):
        if use_intersection and fc in intersection:
            print(f"**{fc}**")
        else:
            print(fc)


if __name__ == "__main__":
    main()
