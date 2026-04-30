#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Verify Bot Synchronization

Checks that all expected bot feed files exist and started within a 3-minute window.

Usage:
    validate-bot-sync.py <raw_data_dir>

Exits with:
    0 - Success (all bots synchronized)
    1 - Failure (missing bots or desynchronized)
"""

import json
import sys
from datetime import datetime
from pathlib import Path


def parse_timestamp(ts_str: str) -> datetime:
    """Parse ISO 8601 timestamp."""
    return datetime.fromisoformat(ts_str.replace("Z", "+00:00"))


def get_first_timestamp(feed_file: Path) -> datetime | None:
    """Get the first timestamp from a feed JSONL file."""
    try:
        with open(feed_file, "r") as f:
            first_line = f.readline().strip()
            if first_line:
                data = json.loads(first_line)
                return parse_timestamp(data["timestamp"])
    except (json.JSONDecodeError, KeyError, FileNotFoundError):
        return None


def verify_synchronized_start(
    raw_dir: Path, expected_count: int = 66, max_spread_seconds: int = 180
) -> bool:
    """
    Verify all bots started within the same time window.

    Args:
        raw_dir: Directory containing feed-*.jsonl files
        expected_count: Expected number of feed files (default: 66 = 65 bots + 1 public)
        max_spread_seconds: Maximum allowed time spread in seconds (default: 180 = 3 minutes)

    Returns:
        True if all checks pass, False otherwise
    """
    print("Checking synchronization of bot start times...")

    # Find all feed files
    feed_files = list(raw_dir.glob("feed-*.jsonl"))

    if len(feed_files) != expected_count:
        print(f"  ERROR: Expected {expected_count} feed files, found {len(feed_files)}")
        print("  Missing files or extra files detected")
        return False

    # Extract first timestamps
    timestamps = []
    for feed_file in feed_files:
        first_ts = get_first_timestamp(feed_file)
        if first_ts is None:
            print(f"  ERROR: File {feed_file.name} has no data or invalid format")
            return False
        timestamps.append(first_ts)

    # Find earliest and latest
    earliest = min(timestamps)
    latest = max(timestamps)

    # Calculate spread
    spread_seconds = (latest - earliest).total_seconds()

    print(f"  Earliest start: {earliest.isoformat()}")
    print(f"  Latest start:   {latest.isoformat()}")
    print(f"  Time spread:    {int(spread_seconds)} seconds")

    if spread_seconds > max_spread_seconds:
        print(
            f"  ERROR: Bots not synchronized! Spread > {max_spread_seconds // 60} minutes"
        )
        return False

    print(f"  OK: Bots are synchronized (within {max_spread_seconds // 60} minutes)")
    return True


def main():
    if len(sys.argv) < 2:
        print("Usage: validate-bot-sync.py <raw_data_dir>")
        print("\nVerifies that:")
        print("  - All 66 expected feed files exist")
        print("  - All files have valid data")
        print("  - All bots started within a 3-minute window")
        sys.exit(1)

    raw_dir = Path(sys.argv[1])

    if not raw_dir.is_dir():
        print(f"ERROR: Directory not found: {raw_dir}")
        sys.exit(1)

    success = verify_synchronized_start(raw_dir)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
