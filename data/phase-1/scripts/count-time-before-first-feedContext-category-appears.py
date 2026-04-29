#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Count Time (Seconds) Before First feedContext Category Appearance

For a given bot account, measures how many seconds elapsed from the first
signal until each feedContext category first appeared in the bot's feed.

Known categories:
  - t-*-blip2
  - nettop*
  - userAff
  - clusterv3:*
  - ner:*

Usage:
    count-time-before-first-feedContext-category-appears.py <handle>

Examples:
    count-time-before-first-feedContext-category-appears.py bot-cA-0.taipei.hsuanyuchou.net
    count-time-before-first-feedContext-category-appears.py public

Output:
    Writes TSV file to 2-processed/time-before-first-feedContext-category_{handle}.tsv
    Columns: category, seconds_before_first_appearance
"""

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


def get_first_timestamp(filepath):
    """
    Get the first timestamp from a JSONL file (interactions or feeds).

    Args:
        filepath: Path to JSONL file

    Returns:
        Datetime of first entry, or None if file doesn't exist or is empty
    """
    if not filepath.exists():
        return None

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
                        return datetime.fromisoformat(
                            timestamp_str.replace("Z", "+00:00")
                        )
                except json.JSONDecodeError:
                    continue
                except Exception:
                    continue
    except FileNotFoundError:
        pass

    return None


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


def main():
    if len(sys.argv) < 2:
        print(
            "Usage: count-time-before-first-feedContext-category-appears.py <handle>",
            file=sys.stderr,
        )
        print("Examples:", file=sys.stderr)
        print(
            "  count-time-before-first-feedContext-category-appears.py bot-cA-0.taipei.hsuanyuchou.net",
            file=sys.stderr,
        )
        print(
            "  count-time-before-first-feedContext-category-appears.py public",
            file=sys.stderr,
        )
        sys.exit(1)

    handle = sys.argv[1]

    # Check if this is a control bot or public observer
    if handle == "public" or "-0-" in handle:
        print(f"Error: '{handle}' does not send signals.", file=sys.stderr)
        print(f"Control bots (signal 0) and public observer do not send signals.", file=sys.stderr)
        print(f"This script measures time from first signal sent.", file=sys.stderr)
        sys.exit(1)

    # Construct file paths
    base_dir = Path(__file__).parent.parent / "1-interim"
    interactions_file = base_dir / f"clipped-interactions-{handle}.jsonl"
    feeds_file = base_dir / f"clipped-feeds-{handle}.jsonl"

    # Get start time from first signal (interaction)
    start_time = get_first_timestamp(interactions_file)

    if start_time is None:
        print(f"Error: No signals found for {handle}.", file=sys.stderr)
        print(f"Expected interactions file: {interactions_file}", file=sys.stderr)
        sys.exit(1)

    # Parse feed context occurrences
    first_occurrences = parse_feed_context_categories(feeds_file)

    # Construct output file path
    output_dir = Path(__file__).parent.parent / "2-processed"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / f"time-before-first-feedContext-category_{handle}.tsv"

    # Write results to file
    with open(output_file, "w", encoding="utf-8") as f:
        # Write header
        f.write("category\tseconds_before_first_appearance\n")

        # Calculate and write results (sorted for consistent output)
        for category, occurrence_time in sorted(first_occurrences.items()):
            seconds_elapsed = (occurrence_time - start_time).total_seconds()
            f.write(f"{category}\t{seconds_elapsed:.2f}\n")

    print(f"Results written to: {output_file}")


if __name__ == "__main__":
    main()
