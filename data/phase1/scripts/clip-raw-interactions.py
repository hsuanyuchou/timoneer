#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Clip raw interaction JSONL files to specified timestamp range.

Reads interaction-*.jsonl files and outputs clipped versions containing only
records within (KEEP_AFTER, KEEP_BEFORE] time range.

Usage:
    clip-raw-interaction.py <input_dir> <output_dir> <keep_after> <keep_before>

Example:
    clip-raw-interaction.py 0-raw 1-interim "2026-04-17T04:11Z" "2026-04-24T04:14Z"
"""

import json
import sys
from datetime import datetime
from pathlib import Path


def clip_interaction_file(input_path, output_path, keep_after_dt, keep_before_dt):
    """Clip an interaction JSONL file to specified timestamp range."""
    total_lines = 0
    kept_lines = 0

    with open(input_path, "r") as infile, open(output_path, "w") as outfile:
        for line in infile:
            line = line.strip()
            if not line:
                continue

            total_lines += 1
            data = json.loads(line)
            timestamp_str = data["timestamp"]
            timestamp_dt = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))

            # Filter: keep_after < timestamp <= keep_before
            if keep_after_dt < timestamp_dt <= keep_before_dt:
                outfile.write(line + "\n")
                kept_lines += 1

    return total_lines, kept_lines


def main():
    if len(sys.argv) != 5:
        print(
            "Usage: clip-raw-interaction.py <input_dir> <output_dir> <keep_after> <keep_before>"
        )
        print("\nExample:")
        print(
            '  clip-raw-interaction.py 0-raw 1-interim "2026-04-17T04:11Z" "2026-04-24T04:14Z"'
        )
        sys.exit(1)

    input_dir = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    keep_after_str = sys.argv[3]
    keep_before_str = sys.argv[4]

    # Parse timestamps
    keep_after_dt = datetime.fromisoformat(keep_after_str.replace("Z", "+00:00"))
    keep_before_dt = datetime.fromisoformat(keep_before_str.replace("Z", "+00:00"))

    output_dir.mkdir(parents=True, exist_ok=True)

    # Process all interaction-*.jsonl files
    interaction_files = sorted(input_dir.glob("interaction-*.jsonl"))

    print(f"Clipping {len(interaction_files)} interaction files...")
    print(f"Keep after:  {keep_after_str}")
    print(f"Keep before: {keep_before_str}")
    duration = keep_before_dt - keep_after_dt
    print(
        f"Duration: {duration.total_seconds() / 86400:.2f} days ({duration.total_seconds() / 3600:.1f} hours)"
    )

    for interaction_file in interaction_files:
        identifier = interaction_file.name.replace("interaction-", "")
        output_file = output_dir / f"clipped-interactions-{identifier}"

        total, kept = clip_interaction_file(
            interaction_file, output_file, keep_after_dt, keep_before_dt
        )
        print(f"  {interaction_file.name}: {kept}/{total} lines kept")

    print(f"Clipped files written to {output_dir}/")


if __name__ == "__main__":
    main()
