#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Clip raw feed JSONL files to specified timepoint range.

Reads feed-*.jsonl files and outputs clipped versions containing only
records within [first_timepoint, last_timepoint] bucket range plus safety margin.

Usage:
    clip-raw-data.py <input_dir> <output_dir> <first_timepoint> <last_timepoint> <interval_seconds> <safety_margin_seconds>

Example:
    clip-raw-data.py 0-raw 1-interim 1 337 1800 180
"""

import json
import sys
from datetime import datetime
from pathlib import Path


def clip_feed_file(
    input_path,
    output_path,
    first_timepoint,
    last_timepoint,
    interval_seconds,
    safety_margin_seconds,
):
    """Clip a feed JSONL file to specified timepoint range with safety margin."""
    original_bot_start_dt = None
    clipped_bot_start_dt = None
    total_lines = 0
    kept_lines = 0

    # Calculate max_seconds relative to the first REMAINING feed
    # The first remaining feed becomes the new reference point (0 seconds)
    max_seconds = (
        last_timepoint - first_timepoint
    ) * interval_seconds + safety_margin_seconds

    with open(input_path, "r") as infile, open(output_path, "w") as outfile:
        for line in infile:
            line = line.strip()
            if not line:
                continue

            total_lines += 1
            data = json.loads(line)
            timestamp_str = data["timestamp"]
            timestamp_dt = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))

            # Set original bot start from first timestamp in file
            if original_bot_start_dt is None:
                original_bot_start_dt = timestamp_dt

            # Calculate bucket index using original bot start
            seconds_from_original_start = (
                timestamp_dt - original_bot_start_dt
            ).total_seconds()
            bucket_index = int(round(seconds_from_original_start / interval_seconds))

            # Check if this bucket should be included
            if bucket_index >= first_timepoint:
                # Set clipped bot start from first included timestamp
                if clipped_bot_start_dt is None:
                    clipped_bot_start_dt = timestamp_dt

                # Calculate seconds from clipped bot start
                seconds_from_clipped_start = (
                    timestamp_dt - clipped_bot_start_dt
                ).total_seconds()

                # Filter: 0 <= seconds_from_clipped_start <= max_seconds
                if seconds_from_clipped_start <= max_seconds:
                    outfile.write(line + "\n")
                    kept_lines += 1

    return total_lines, kept_lines


def main():
    if len(sys.argv) != 7:
        print(
            "Usage: clip-raw-data.py <input_dir> <output_dir> <first_timepoint> <last_timepoint> <interval_seconds> <safety_margin_seconds>"
        )
        print("\nExample:")
        print("  clip-raw-data.py 0-raw 1-interim 1 337 1800 180")
        sys.exit(1)

    input_dir = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    first_timepoint = int(sys.argv[3])
    last_timepoint = int(sys.argv[4])
    interval_seconds = int(sys.argv[5])
    safety_margin_seconds = int(sys.argv[6])

    output_dir.mkdir(parents=True, exist_ok=True)

    # Process all feed-*.jsonl files
    feed_files = sorted(input_dir.glob("feed-*.jsonl"))

    print(
        f"Clipping {len(feed_files)} feed files to timepoint range [{first_timepoint}, {last_timepoint}]..."
    )
    print(
        f"Interval: {interval_seconds}s ({interval_seconds / 60:.0f} min), Safety margin: {safety_margin_seconds}s ({safety_margin_seconds / 60:.0f} min)"
    )
    max_seconds = (
        last_timepoint - first_timepoint
    ) * interval_seconds + safety_margin_seconds
    print(
        f"Upper bound: {max_seconds}s ({max_seconds / 60:.1f} min from first included feed)"
    )

    for feed_file in feed_files:
        identifier = feed_file.name.replace("feed-", "")
        output_file = output_dir / f"clipped-feed-{identifier}"

        total, kept = clip_feed_file(
            feed_file,
            output_file,
            first_timepoint,
            last_timepoint,
            interval_seconds,
            safety_margin_seconds,
        )
        print(f"  {feed_file.name}: {kept}/{total} lines kept")

    print(f"Clipped files written to {output_dir}/")


if __name__ == "__main__":
    main()
