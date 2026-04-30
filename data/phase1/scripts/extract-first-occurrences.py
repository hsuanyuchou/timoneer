#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Find First feedContext Occurrence

Reads a TSV file (timestamp, uri, feedContext) and prints the first occurrence
of each unique feedContext with its timestamp.

Usage:
    extract-first-occurrences.py <filename.tsv>
"""

import csv
import sys


def main():
    # Ensure a filename is provided
    if len(sys.argv) < 2:
        print("Usage: extract-first-occurrences.py <filename.tsv>", file=sys.stderr)
        sys.exit(1)

    filename = sys.argv[1]
    seen_contexts = set()

    try:
        with open(filename, "r", newline="", encoding="utf-8") as f:
            reader = csv.reader(f, delimiter="\t")

            for row in reader:
                # Ensure the row has enough columns
                if len(row) < 3:
                    continue

                timestamp = row[0]
                feed_context = row[2]

                # If this is a new context, print it and add to the set
                if feed_context not in seen_contexts:
                    print(f"{timestamp}\t{feed_context}")
                    seen_contexts.add(feed_context)

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.", file=sys.stderr)
        sys.exit(1)
    except csv.Error as e:
        print(f"CSV parsing error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
