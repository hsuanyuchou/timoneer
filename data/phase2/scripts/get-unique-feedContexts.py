#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

"""
Extract unique feedContext values from (_, _, feedContext, _) TSV files.

Usage:
    ./get-unique-feedContexts.py <FILE> [FILE2 ...]
    ./get-unique-feedContexts.py *_public.tsv
    ./get-unique-feedContexts.py *_bot-0-rM-*.*.tsv
"""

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
    if len(sys.argv) < 2:
        print("Usage: get-unique-feedContexts.py <FILE> [FILE2 ...]", file=sys.stderr)
        print("       get-unique-feedContexts.py *_public.tsv", file=sys.stderr)
        print("       get-unique-feedContexts.py *_bot-0-rM-*.*.tsv", file=sys.stderr)
        sys.exit(1)

    paths = [Path(p) for p in sys.argv[1:]]

    all_feedcontexts = set()
    for path in paths:
        feedcontexts = get_unique_feedcontexts(path)
        all_feedcontexts.update(feedcontexts)

    for fc in sorted(all_feedcontexts):
        print(fc)


if __name__ == "__main__":
    main()
