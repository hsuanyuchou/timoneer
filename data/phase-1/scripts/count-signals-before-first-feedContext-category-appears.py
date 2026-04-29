#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Count Signals Before First feedContext Category Appearance

For a given bot account, counts how many interaction signals were sent
before the first feedContext from each category appeared in the bot's feed.

Known categories:
  - t-*-blip2
  - nettop*
  - userAff
  - clusterv3:*
  - ner:*

Usage:
    count-signals-before-first-feedContext-category-appears.py <handle>

Examples:
    count-signals-before-first-feedContext-category-appears.py bot-cA-0.taipei.hsuanyuchou.net
    count-signals-before-first-feedContext-category-appears.py public

Output:
    Writes TSV file to 2-processed/signals-before-first-feedContext-category_{handle}.tsv
    Columns: category, signals_before_first_appearance
"""

import bisect
import json
import sys
from datetime import datetime
from pathlib import Path


def categorize_feedcontext(feed_context):
    """
    Categorize a feedContext string into its category.

    Args:
        feed_context: feedContext string (e.g., "t-pets-blip2", "clusterv3:0")

    Returns:
        Category string (e.g., "t-*-blip2", "clusterv3:*") or None if unknown
    """
    if not feed_context:
        return None

    # Topic-based: t-*-blip2
    if feed_context.startswith("t-") and feed_context.endswith("-blip2"):
        return "t-*-blip2"

    # Network top: nettop*
    if feed_context.startswith("nettop"):
        return "nettop*"

    # User affinity: exact match
    if feed_context == "userAff":
        return "userAff"

    # Cluster-based: clusterv3:*
    if feed_context.startswith("clusterv3:"):
        return "clusterv3:*"

    # Named entity recognition: ner:*
    if feed_context.startswith("ner:"):
        return "ner:*"

    # Unknown category
    return None


def parse_signal_timestamps(filepath):
    """
    Parse clipped-interactions JSONL file and extract signal timestamps.

    Args:
        filepath: Path to clipped-interactions-*.jsonl file

    Returns:
        Sorted list of datetime objects representing when signals were sent
    """
    timestamps = []

    if not filepath.exists():
        # Control bots have no interactions file
        return timestamps

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                try:
                    data = json.loads(line)
                    timestamp_str = data.get("timestamp")
                    if timestamp_str:
                        timestamp_dt = datetime.fromisoformat(
                            timestamp_str.replace("Z", "+00:00")
                        )
                        timestamps.append(timestamp_dt)
                except json.JSONDecodeError:
                    continue
                except Exception:
                    continue
    except FileNotFoundError:
        pass

    return sorted(timestamps)


def parse_feed_context_categories(filepath):
    """
    Parse clipped-feeds JSONL file and find first occurrence of each feedContext category.

    Args:
        filepath: Path to clipped-feeds-*.jsonl file

    Returns:
        Dict mapping category → first occurrence datetime
    """
    first_occurrences = {}

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                try:
                    data = json.loads(line)
                    timestamp_str = data.get("timestamp")
                    if not timestamp_str:
                        continue

                    timestamp_dt = datetime.fromisoformat(
                        timestamp_str.replace("Z", "+00:00")
                    )

                    # Extract feed items from message
                    feed_list = []
                    if "message" in data:
                        if "data" in data["message"]:
                            feed_list = data["message"]["data"].get("feed", [])
                        elif "hydratedFeed" in data["message"]:
                            feed_list = data["message"]["hydratedFeed"].get("feed", [])

                    if isinstance(feed_list, list):
                        for item in feed_list:
                            feed_context = item.get("feedContext")
                            if not feed_context:
                                continue

                            # Categorize and record first occurrence per category
                            category = categorize_feedcontext(feed_context)
                            if category and category not in first_occurrences:
                                first_occurrences[category] = timestamp_dt

                except json.JSONDecodeError:
                    continue
                except Exception:
                    continue

    except FileNotFoundError:
        print(f"Error: Feed file '{filepath}' not found.", file=sys.stderr)
        sys.exit(1)

    return first_occurrences


def count_signals_before(signal_times, occurrence_time):
    """
    Count how many signals were sent before the given occurrence time.

    Args:
        signal_times: Sorted list of signal timestamps
        occurrence_time: Datetime when category first appeared

    Returns:
        Number of signals sent strictly before occurrence_time
    """
    # Use binary search to find insertion point
    # bisect_left gives index where occurrence_time would be inserted
    # to maintain sorted order, which equals count of elements < occurrence_time
    return bisect.bisect_left(signal_times, occurrence_time)


def main():
    if len(sys.argv) < 2:
        print(
            "Usage: count-signals-before-first-feedContext-category-appears.py <handle>",
            file=sys.stderr,
        )
        print("Examples:", file=sys.stderr)
        print(
            "  count-signals-before-first-feedContext-category-appears.py bot-cA-0.taipei.hsuanyuchou.net",
            file=sys.stderr,
        )
        print(
            "  count-signals-before-first-feedContext-category-appears.py public",
            file=sys.stderr,
        )
        sys.exit(1)

    handle = sys.argv[1]

    # Construct file paths
    base_dir = Path(__file__).parent.parent / "1-interim"
    interactions_file = base_dir / f"clipped-interactions-{handle}.jsonl"
    feeds_file = base_dir / f"clipped-feeds-{handle}.jsonl"

    # Parse data
    signal_times = parse_signal_timestamps(interactions_file)
    first_occurrences = parse_feed_context_categories(feeds_file)

    # Construct output file path
    output_dir = Path(__file__).parent.parent / "2-processed"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / f"signals-before-first-feedContext-category_{handle}.tsv"

    # Write results to file
    with open(output_file, "w", encoding="utf-8") as f:
        # Write header
        f.write("category\tsignals_before_first_appearance\n")

        # Calculate and write results (sorted for consistent output)
        for category, occurrence_time in sorted(first_occurrences.items()):
            count = count_signals_before(signal_times, occurrence_time)
            f.write(f"{category}\t{count}\n")

    print(f"Results written to: {output_file}")


if __name__ == "__main__":
    main()
