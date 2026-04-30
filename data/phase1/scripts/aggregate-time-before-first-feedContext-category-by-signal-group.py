#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Aggregate Time Before First feedContext Category by Signal Group

Aggregates the time-before-first-feedContext-category results for all bot
replicas in a signal group.

Usage:
    aggregate-time-before-first-feedContext-category-by-signal-group.py <signal_code>

Examples:
    aggregate-time-before-first-feedContext-category-by-signal-group.py rM
    aggregate-time-before-first-feedContext-category-by-signal-group.py cA
    aggregate-time-before-first-feedContext-category-by-signal-group.py iL

Note: Cannot be used with signal code '0' (control) as control bots do not send signals.

Output:
    Writes TSV file to 2-processed/time-before-first-feedContext-category_signal-{signal_code}_aggregated.tsv
    Columns: category, seconds_before_first_appearance [0, 1, 2, 3, 4]
    Values: Lists of elapsed seconds from each replica
"""

import sys
from collections import defaultdict
from pathlib import Path


def read_time_measurements(filepath):
    """
    Read time-before-first-feedContext-category TSV file.

    Args:
        filepath: Path to TSV file

    Returns:
        Dict mapping category → seconds elapsed, or None if file not found
    """
    if not filepath.exists():
        return None

    result = {}
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            # Skip header
            next(f)

            for line in f:
                line = line.strip()
                if not line:
                    continue

                parts = line.split("\t")
                if len(parts) >= 2:
                    category = parts[0]
                    seconds = float(parts[1])
                    result[category] = seconds

    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"Error reading {filepath}: {e}", file=sys.stderr)
        return None

    return result


def main():
    if len(sys.argv) < 2:
        print(
            "Usage: aggregate-time-before-first-feedContext-category-by-signal-group.py <signal_code>",
            file=sys.stderr,
        )
        print("Examples:", file=sys.stderr)
        print(
            "  aggregate-time-before-first-feedContext-category-by-signal-group.py rM",
            file=sys.stderr,
        )
        print(
            "  aggregate-time-before-first-feedContext-category-by-signal-group.py cA",
            file=sys.stderr,
        )
        print(
            "  aggregate-time-before-first-feedContext-category-by-signal-group.py iL",
            file=sys.stderr,
        )
        print(
            "\nNote: Cannot be used with signal '0' (control bots do not send signals)",
            file=sys.stderr,
        )
        sys.exit(1)

    signal_code = sys.argv[1]

    # Check for control group
    if signal_code == "0":
        print("Error: Control bots (signal 0) do not send signals.", file=sys.stderr)
        print("Time measurements require a bot that sends signals.", file=sys.stderr)
        sys.exit(1)

    # Phase 1 replica IDs: 0, 1, 2, 3, 4
    replica_ids = [0, 1, 2, 3, 4]

    # Collect data from all replicas
    base_dir = Path(__file__).parent.parent / "2-processed"
    replica_data = {}
    all_categories = set()

    for replica_id in replica_ids:
        handle = f"bot-{signal_code}-{replica_id}.taipei.hsuanyuchou.net"
        filepath = base_dir / f"time-before-first-feedContext-category_{handle}.tsv"

        times = read_time_measurements(filepath)
        if times is None:
            print(
                f"Warning: Could not read data for replica {replica_id} at {filepath}",
                file=sys.stderr,
            )
            replica_data[replica_id] = {}
        else:
            replica_data[replica_id] = times
            all_categories.update(times.keys())

    if not all_categories:
        print(
            f"Error: No data found for signal group '{signal_code}'", file=sys.stderr
        )
        sys.exit(1)

    # Construct output file path
    output_file = base_dir / f"time-before-first-feedContext-category_signal-{signal_code}_aggregated.tsv"

    # Write aggregated results
    with open(output_file, "w", encoding="utf-8") as f:
        # Write header with replica IDs
        replica_ids_str = ", ".join(str(r) for r in replica_ids)
        f.write(f"category\tseconds_before_first_appearance [{replica_ids_str}]\n")

        # Write data for each category (sorted)
        for category in sorted(all_categories):
            # Collect times for this category across all replicas
            times = []
            for replica_id in replica_ids:
                time_val = replica_data[replica_id].get(category)
                if time_val is not None:
                    times.append(f"{time_val:.2f}")
                else:
                    # Category not present for this replica (use empty or NA)
                    times.append("NA")

            times_str = "[" + ", ".join(times) + "]"
            f.write(f"{category}\t{times_str}\n")

    print(f"Results written to: {output_file}")


if __name__ == "__main__":
    main()
