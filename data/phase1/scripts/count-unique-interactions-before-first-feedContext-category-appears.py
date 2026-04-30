#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Count Unique Interactions Before First feedContext Category Appearance

For a given bot account, counts how many unique (interaction_type, post_uri)
pairs were sent before the first feedContext from each category appeared.

Known categories:
  - t-*-blip2
  - nettop*
  - userAff
  - clusterv3:*
  - ner:*

Usage:
    count-unique-interactions-before-first-feedContext-category-appears.py <handle>

Examples:
    count-unique-interactions-before-first-feedContext-category-appears.py bot-cA-0.taipei.hsuanyuchou.net
    count-unique-interactions-before-first-feedContext-category-appears.py public

Output:
    Writes TSV file to 2-processed/unique-interactions-before-first-feedContext-category_{handle}.tsv
    Columns: category, unique_interactions_before_first_appearance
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


def parse_interaction_events(filepath):
    """
    Parse clipped-interactions JSONL file and extract interaction events.

    Args:
        filepath: Path to clipped-interactions-*.jsonl file

    Returns:
        List of tuples: (timestamp, interaction_type, post_uri), sorted by timestamp
    """
    events = []

    if not filepath.exists():
        # Control bots have no interactions file
        return events

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                try:
                    data = json.loads(line)
                    timestamp_str = data.get("timestamp")
                    message = data.get("message", {})
                    event = message.get("event")
                    item = message.get("item")

                    if timestamp_str and event and item:
                        timestamp_dt = datetime.fromisoformat(
                            timestamp_str.replace("Z", "+00:00")
                        )
                        events.append((timestamp_dt, event, item))
                except json.JSONDecodeError:
                    continue
                except Exception:
                    continue
    except FileNotFoundError:
        pass

    return sorted(events, key=lambda x: x[0])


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


def count_unique_interactions_before(interaction_events, occurrence_time):
    """
    Count unique (interaction_type, post_uri) pairs before the given occurrence time.

    Args:
        interaction_events: List of (timestamp, interaction_type, post_uri) tuples
        occurrence_time: Datetime when category first appeared

    Returns:
        Number of unique (interaction_type, post_uri) pairs before occurrence_time
    """
    unique_pairs = set()

    for timestamp, interaction_type, post_uri in interaction_events:
        if timestamp < occurrence_time:
            unique_pairs.add((interaction_type, post_uri))
        else:
            # Events are sorted, so we can stop early
            break

    return len(unique_pairs)


def main():
    if len(sys.argv) < 2:
        print(
            "Usage: count-unique-interactions-before-first-feedContext-category-appears.py <handle>",
            file=sys.stderr,
        )
        print("Examples:", file=sys.stderr)
        print(
            "  count-unique-interactions-before-first-feedContext-category-appears.py bot-cA-0.taipei.hsuanyuchou.net",
            file=sys.stderr,
        )
        print(
            "  count-unique-interactions-before-first-feedContext-category-appears.py public",
            file=sys.stderr,
        )
        sys.exit(1)

    handle = sys.argv[1]

    # Construct file paths
    base_dir = Path(__file__).parent.parent / "1-interim"
    interactions_file = base_dir / f"clipped-interactions-{handle}.jsonl"
    feeds_file = base_dir / f"clipped-feeds-{handle}.jsonl"

    # Parse data
    interaction_events = parse_interaction_events(interactions_file)
    first_occurrences = parse_feed_context_categories(feeds_file)

    # Construct output file path
    output_dir = Path(__file__).parent.parent / "2-processed"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / f"unique-interactions-before-first-feedContext-category_{handle}.tsv"

    # Write results to file
    with open(output_file, "w", encoding="utf-8") as f:
        # Write header
        f.write("category\tunique_interactions_before_first_appearance\n")

        # Calculate and write results (sorted for consistent output)
        for category, occurrence_time in sorted(first_occurrences.items()):
            count = count_unique_interactions_before(interaction_events, occurrence_time)
            f.write(f"{category}\t{count}\n")

    print(f"Results written to: {output_file}")


if __name__ == "__main__":
    main()
