#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Check whether posts that received interaction signals ever reappear
in subsequent feed requests.

Usage:
    script.py <feed_file> <interaction_file> [max_timepoints]

Args:
    max_timepoints: Maximum number of 30-min timepoint buckets from bot's first timestamp (e.g., 144 for 3 days)
"""

import json
import sys
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple


def parse_timestamp(ts: str) -> datetime:
    """Parse ISO 8601 timestamp."""
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def should_skip_timepoint(
    timestamp: datetime,
    seen_buckets: Set[int],
    bot_start: Optional[datetime],
    max_timepoints: Optional[int],
    first_timepoint: int = 0,
) -> Tuple[bool, datetime, Set[int]]:
    """
    Check if we should skip this timepoint based on max_timepoints and first_timepoint filters.

    Returns:
        (should_skip, bot_start, seen_buckets) - updated values
    """
    if max_timepoints is None and first_timepoint == 0:
        return False, bot_start, seen_buckets

    # Set bot start time from first timestamp
    if bot_start is None:
        bot_start = timestamp

    # Group timestamps into 30-minute buckets from bot start
    minutes_from_start = (timestamp - bot_start).total_seconds() / 60
    bucket_index = int(round(minutes_from_start / 30.0))

    # Skip timepoints before first_timepoint
    if bucket_index < first_timepoint:
        return True, bot_start, seen_buckets

    # Track unique timepoint buckets
    seen_buckets.add(bucket_index)

    # Skip if we've exceeded max_timepoints
    if max_timepoints is not None and len(seen_buckets) > max_timepoints:
        return True, bot_start, seen_buckets

    return False, bot_start, seen_buckets


def load_interactions(
    interaction_file: str,
    max_timepoints: Optional[int] = None,
    first_timepoint: int = 0,
) -> List[Dict]:
    """
    Load interactions from JSONL file.
    Returns list of interactions with: item URI, reqId, timestamp, event type.

    Args:
        interaction_file: Path to interaction JSONL file
        max_timepoints: Maximum number of 30-min timepoint buckets from bot's first timestamp
        first_timepoint: First timepoint bucket to include (default: 0)
    """
    interactions = []
    seen_timepoint_buckets = set()
    bot_start = None

    with open(interaction_file, "r") as f:
        for line in f:
            if line.strip():
                data = json.loads(line)
                msg = data["message"]
                timestamp = parse_timestamp(data["timestamp"])

                # Apply timepoint bucket filter if specified
                should_skip, bot_start, seen_timepoint_buckets = should_skip_timepoint(
                    timestamp, seen_timepoint_buckets, bot_start, max_timepoints, first_timepoint
                )
                if should_skip:
                    continue

                interactions.append(
                    {
                        "item": msg["item"],
                        "reqId": msg["reqId"],
                        "event": msg["event"].split("#")[1],  # Extract event name
                        "timestamp": timestamp,
                    }
                )
    return sorted(interactions, key=lambda x: x["timestamp"])


def load_feeds(
    feed_file: str,
    max_timepoints: Optional[int] = None,
    first_timepoint: int = 0,
) -> List[Dict]:
    """
    Load feeds from JSONL file.
    Returns list of feed requests with: reqId, timestamp, post URIs.

    Args:
        feed_file: Path to feed JSONL file
        max_timepoints: Maximum number of 30-min timepoint buckets from bot's first timestamp
        first_timepoint: First timepoint bucket to include (default: 0)
    """
    feeds = []
    seen_timepoint_buckets = set()
    bot_start = None

    with open(feed_file, "r") as f:
        for line in f:
            if line.strip():
                data = json.loads(line)
                msg = data["message"]
                timestamp = parse_timestamp(data["timestamp"])

                # Apply timepoint bucket filter if specified
                should_skip, bot_start, seen_timepoint_buckets = should_skip_timepoint(
                    timestamp, seen_timepoint_buckets, bot_start, max_timepoints, first_timepoint
                )
                if should_skip:
                    continue

                # Extract post URIs from feed
                post_uris = set()
                if "hydratedFeed" in msg and "feed" in msg["hydratedFeed"]:
                    for item in msg["hydratedFeed"]["feed"]:
                        if "post" in item and "uri" in item["post"]:
                            post_uris.add(item["post"]["uri"])

                feeds.append(
                    {
                        "reqId": msg.get("reqId", ""),
                        "timestamp": timestamp,
                        "posts": post_uris,
                    }
                )

    return sorted(feeds, key=lambda x: x["timestamp"])


def analyze_post_reappearance(interactions: List[Dict], feeds: List[Dict]) -> Dict:
    """
    Analyze whether interacted posts reappear in subsequent feeds.

    Returns statistics by event type:
    - total_interactions: number of interactions of this type
    - reappeared: number of interacted posts that reappeared in later feeds
    - disappeared: number of interacted posts that never reappeared
    - reappearance_details: list of cases where posts reappeared
    """
    stats_by_event = defaultdict(
        lambda: {
            "total_interactions": 0,
            "reappeared": 0,
            "disappeared": 0,
            "reappearance_details": [],
        }
    )

    # For each interaction, find subsequent feeds and check for reappearance
    for interaction in interactions:
        event_type = interaction["event"]
        stats_by_event[event_type]["total_interactions"] += 1

        interaction_time = interaction["timestamp"]
        interacted_post_uri = interaction["item"]

        # Find all feeds that came after this interaction
        subsequent_feeds = [
            feed for feed in feeds if feed["timestamp"] > interaction_time
        ]

        # Check if the interacted post appears in any subsequent feed
        reappeared = False
        reappearance_count = 0
        first_reappearance = None

        for feed in subsequent_feeds:
            if interacted_post_uri in feed["posts"]:
                reappeared = True
                reappearance_count += 1
                if first_reappearance is None:
                    first_reappearance = feed["timestamp"]

        if reappeared:
            stats_by_event[event_type]["reappeared"] += 1
            stats_by_event[event_type]["reappearance_details"].append(
                {
                    "post_uri": interacted_post_uri,
                    "interaction_time": interaction_time.isoformat(),
                    "first_reappearance": first_reappearance.isoformat(),
                    "total_reappearances": reappearance_count,
                    "time_until_reappearance": str(
                        first_reappearance - interaction_time
                    ),
                }
            )
        else:
            stats_by_event[event_type]["disappeared"] += 1

    return dict(stats_by_event)


def print_report(stats: Dict):
    """Print a readable report of the analysis."""
    print("=" * 80)
    print("POST REAPPEARANCE ANALYSIS")
    print("=" * 80)
    print("\nThis analysis checks whether posts that received interaction signals")
    print("reappear in subsequent feed requests.")
    print("\nFor each event type:")
    print("  - REAPPEARED: interacted posts that showed up in later feeds")
    print("  - DISAPPEARED: interacted posts that never showed up again")
    print("\n" + "=" * 80)
    print()

    for event_type in sorted(stats.keys()):
        event_stats = stats[event_type]
        total = event_stats["total_interactions"]
        reappeared = event_stats["reappeared"]
        disappeared = event_stats["disappeared"]

        reappear_pct = (reappeared / total * 100) if total > 0 else 0
        disappear_pct = (disappeared / total * 100) if total > 0 else 0

        print(f"Event: {event_type}")
        print(f"  Total interactions:     {total}")
        print(f"  Posts that REAPPEARED:  {reappeared} ({reappear_pct:.1f}%)")
        print(f"  Posts that DISAPPEARED: {disappeared} ({disappear_pct:.1f}%)")
        print()

        # Characterize reappearance behavior
        if disappear_pct >= 80:
            print(f"  [+] Strong suppression effect (>=80% disappeared)")
        elif disappear_pct >= 50:
            print(f"  [?] Moderate suppression effect (>=50% disappeared)")
        elif total > 0:
            print(f"  [-] Weak or no suppression effect (<50% disappeared)")
        print()

        # Show sample reappearances
        if reappeared > 0:
            details = event_stats["reappearance_details"]
            print(f"  Sample reappearances (showing up to 3):")
            for detail in details[:3]:
                print(f"    - Post: ...{detail['post_uri'][-20:]}")
                print(
                    f"      Time until reappearance: {detail['time_until_reappearance']}"
                )
                print(f"      Total times reappeared: {detail['total_reappearances']}")
            print()

        print("-" * 80)
        print()


def main():
    if len(sys.argv) < 3:
        print(
            "Usage: python analyze-post-reappearance.py <feed-file.jsonl> <interaction-file.jsonl> [max_timepoints] [first_timepoint]"
        )
        print("\nArgs:")
        print(
            "  max_timepoints: Maximum number of 30-min timepoint buckets from bot's first timestamp (e.g., 144 for 3 days)"
        )
        print(
            "  first_timepoint: First timepoint bucket to include (default: 0). Use 1 to skip the first timepoint."
        )
        print("\nExample:")
        print(
            "  python analyze-post-reappearance.py feed-bot1c.jsonl interaction-bot1c.jsonl 144 1"
        )
        print(
            "\nPer-bot mode: Counts timepoint buckets from each bot's own first timestamp."
        )
        print(
            "              Timestamps are grouped into 30-minute buckets to handle cron variance."
        )
        sys.exit(1)

    feed_file = sys.argv[1]
    interaction_file = sys.argv[2]
    max_timepoints = int(sys.argv[3]) if len(sys.argv) > 3 else None
    first_timepoint = int(sys.argv[4]) if len(sys.argv) > 4 else 0

    if max_timepoints is not None:
        print(
            f"Limiting analysis to first {max_timepoints} timepoint buckets (~{max_timepoints * 30 / 60:.1f} hours) from bot's first timestamp\n"
        )
    if first_timepoint > 0:
        print(
            f"Skipping first {first_timepoint} timepoint bucket(s) (~{first_timepoint * 30 / 60:.1f} hours)\n"
        )

    print(f"Loading interactions from: {interaction_file}")
    interactions = load_interactions(interaction_file, max_timepoints, first_timepoint)
    print(f"  Loaded {len(interactions)} interactions\n")

    print(f"Loading feeds from: {feed_file}")
    feeds = load_feeds(feed_file, max_timepoints, first_timepoint)
    print(f"  Loaded {len(feeds)} feed requests\n")

    print("Analyzing post reappearance patterns...")
    stats = analyze_post_reappearance(interactions, feeds)
    print()

    print_report(stats)


if __name__ == "__main__":
    main()
