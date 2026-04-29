#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Count Signals Before feedContext First Appearance

For a given bot account, counts how many interaction signals were sent
before each feedContext category first appeared in the bot's feed.

Usage:
    count-signals-before-first-feedContext-appears.py <handle>

Examples:
    count-signals-before-first-feedContext-appears.py bot-cA-0.taipei.hsuanyuchou.net
    count-signals-before-first-feedContext-appears.py public

Output:
    Tab-separated table with columns: feedContext, signals_before_first_appearance
"""

import bisect
import json
import sys
from datetime import datetime
from pathlib import Path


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


def parse_feed_contexts(filepath):
    """
    Parse clipped-feeds JSONL file and find first occurrence of each feedContext.

    Args:
        filepath: Path to clipped-feeds-*.jsonl file

    Returns:
        Dict mapping feedContext → first occurrence datetime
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

                            # Record first occurrence
                            if feed_context not in first_occurrences:
                                first_occurrences[feed_context] = timestamp_dt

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
        occurrence_time: Datetime when feedContext first appeared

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
            "Usage: count-signals-before-first-feedContext-appears.py <handle>",
            file=sys.stderr,
        )
        print(
            "Examples:", file=sys.stderr
        )
        print(
            "  count-signals-before-first-feedContext-appears.py bot-cA-0.taipei.hsuanyuchou.net", file=sys.stderr
        )
        print(
            "  count-signals-before-first-feedContext-appears.py public", file=sys.stderr
        )
        sys.exit(1)

    handle = sys.argv[1]

    # Construct file paths
    base_dir = Path(__file__).parent.parent / "1-interim"
    interactions_file = base_dir / f"clipped-interactions-{handle}.jsonl"
    feeds_file = base_dir / f"clipped-feeds-{handle}.jsonl"

    # Parse data
    signal_times = parse_signal_timestamps(interactions_file)
    first_occurrences = parse_feed_contexts(feeds_file)

    # Output header
    print("feedContext\tsignals_before_first_appearance")

    # Calculate and print results
    for feed_context, occurrence_time in sorted(first_occurrences.items()):
        count = count_signals_before(signal_times, occurrence_time)
        print(f"{feed_context}\t{count}")


if __name__ == "__main__":
    main()
