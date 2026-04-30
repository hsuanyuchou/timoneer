#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

import json
import sys
from datetime import datetime


def extract_feed_data(file_path, max_timepoints=None, first_timepoint=0):
    """
    Reads a JSONL file and prints (epoch, timestamp, feedContext, postUri)
    tuples for each object in the .message.data.feed array.

    Args:
        file_path: Path to JSONL file
        max_timepoints: Maximum number of unique timepoint buckets from bot's first timestamp (default: None = all)
                       Timestamps are grouped into 10-minute buckets to handle cron variance.
        first_timepoint: First timepoint bucket to include (default: 0 = include all from start)
                        Use 1 to skip the first timepoint bucket.
    """
    seen_timepoint_buckets = set()  # Track unique timepoint buckets
    bucket_to_epoch = {}  # Map bucket_index to epoch (starting at 0)
    bot_start_dt = None  # Will be set to first timestamp in file
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line_number, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue

                try:
                    data = json.loads(line)

                    assert "timestamp" in data
                    timestamp_str = data.get("timestamp")
                    timestamp_dt = datetime.fromisoformat(
                        timestamp_str.replace("Z", "+00:00")
                    )

                    # Set bot start time from first timestamp
                    if bot_start_dt is None:
                        bot_start_dt = timestamp_dt

                    # Group timestamps into 10-minute buckets from bot start (Phase 2: 10-min intervals)
                    minutes_from_start = (
                        timestamp_dt - bot_start_dt
                    ).total_seconds() / 60
                    bucket_index = int(
                        round(minutes_from_start / 10.0)
                    )  # Which 10-min bucket

                    # Apply timepoint bucket filter if specified
                    if max_timepoints is not None or first_timepoint > 0:
                        # Skip timepoints before first_timepoint
                        if bucket_index < first_timepoint:
                            continue

                        # Track unique timepoint buckets
                        seen_timepoint_buckets.add(bucket_index)

                        # Stop if we've seen more than max_timepoints unique buckets
                        if (
                            max_timepoints is not None
                            and len(seen_timepoint_buckets) > max_timepoints
                        ):
                            return

                    # Assign epoch number (0-indexed, based on bucket order)
                    if bucket_index not in bucket_to_epoch:
                        bucket_to_epoch[bucket_index] = len(bucket_to_epoch)
                    epoch = bucket_to_epoch[bucket_index]

                    assert "message" in data
                    feed_list = []
                    if "data" in data["message"]:
                        feed_list = data["message"]["data"].get("feed", [])
                    elif "hydratedFeed" in data["message"]:
                        feed_list = data["message"]["hydratedFeed"].get("feed", [])

                    if isinstance(feed_list, list):
                        for item in feed_list:
                            post_uri = item.get("post", {}).get("uri")
                            feed_context = item.get("feedContext")
                            print(
                                epoch, timestamp_str, feed_context, post_uri, sep="\t"
                            )

                except json.JSONDecodeError:
                    print(
                        f"Skipping invalid JSON on line {line_number}", file=sys.stderr
                    )
                except Exception as e:
                    print(f"Error on line {line_number}: {e}", file=sys.stderr)

    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(
            "Usage: feed-jsonl-to-epoch-timestamp-feedContext-uri.py ./path/to/feed-account.nickname.jsonl [max_timepoints] [first_timepoint]"
        )
        print("\nArgs:")
        print(
            "  max_timepoints: Maximum number of 10-min timepoint buckets from bot's first timestamp (e.g., 145 for 1 day)"
        )
        print(
            "  first_timepoint: First timepoint bucket to include (default: 0). Use 1 to skip the first timepoint."
        )
        print(
            "\nPer-bot mode: Counts timepoint buckets from each bot's own first timestamp."
        )
        print(
            "              Timestamps are grouped into 10-minute buckets using rounding."
        )
        print(
            "              E.g., T00:09, T00:10, T00:11 all map to the same timepoint bucket."
        )
        print(
            "\nNote: Assumes all bots started within a short window (verified separately)."
        )
        sys.exit(1)

    file_path = sys.argv[1]
    max_timepoints = int(sys.argv[2]) if len(sys.argv) > 2 else None
    first_timepoint = int(sys.argv[3]) if len(sys.argv) > 3 else 0

    extract_feed_data(file_path, max_timepoints, first_timepoint)
