#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Aggregate Unique Interactions Before First feedContext Category by Signal Group

Aggregates the unique-interactions-before-first-feedContext-category results for all bot
replicas in a signal group.

Usage:
    aggregate-unique-interactions-before-first-feedContext-category-by-signal-group.py <signal_code>

Examples:
    aggregate-unique-interactions-before-first-feedContext-category-by-signal-group.py rM
    aggregate-unique-interactions-before-first-feedContext-category-by-signal-group.py cA
    aggregate-unique-interactions-before-first-feedContext-category-by-signal-group.py 0

Output:
    Writes TSV file to 2-processed/unique-interactions-before-first-feedContext-category_signal-{signal_code}_aggregated.tsv
    Columns: category, unique_interactions_before_first_appearance [0, 1, 2, 3, 4]
    Values: Lists of unique interaction counts from each replica
"""

import sys
from collections import defaultdict
from pathlib import Path


def read_unique_interaction_counts(filepath):
    """
    Read unique-interactions-before-first-feedContext-category TSV file.

    Args:
        filepath: Path to TSV file

    Returns:
        Dict mapping category → unique interaction count, or None if file not found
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
                    count = int(parts[1])
                    result[category] = count

    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"Error reading {filepath}: {e}", file=sys.stderr)
        return None

    return result


def main():
    if len(sys.argv) < 2:
        print(
            "Usage: aggregate-unique-interactions-before-first-feedContext-category-by-signal-group.py <signal_code>",
            file=sys.stderr,
        )
        print("Examples:", file=sys.stderr)
        print(
            "  aggregate-unique-interactions-before-first-feedContext-category-by-signal-group.py rM",
            file=sys.stderr,
        )
        print(
            "  aggregate-unique-interactions-before-first-feedContext-category-by-signal-group.py cA",
            file=sys.stderr,
        )
        print(
            "  aggregate-unique-interactions-before-first-feedContext-category-by-signal-group.py 0",
            file=sys.stderr,
        )
        sys.exit(1)

    signal_code = sys.argv[1]

    # Phase 1 replica IDs: 0, 1, 2, 3, 4
    replica_ids = [0, 1, 2, 3, 4]

    # Collect data from all replicas
    base_dir = Path(__file__).parent.parent / "2-processed"
    replica_data = {}
    all_categories = set()

    for replica_id in replica_ids:
        handle = f"bot-{signal_code}-{replica_id}.taipei.hsuanyuchou.net"
        filepath = base_dir / f"unique-interactions-before-first-feedContext-category_{handle}.tsv"

        counts = read_unique_interaction_counts(filepath)
        if counts is None:
            print(
                f"Warning: Could not read data for replica {replica_id} at {filepath}",
                file=sys.stderr,
            )
            replica_data[replica_id] = {}
        else:
            replica_data[replica_id] = counts
            all_categories.update(counts.keys())

    if not all_categories:
        print(
            f"Error: No data found for signal group '{signal_code}'", file=sys.stderr
        )
        sys.exit(1)

    # Construct output file path
    output_file = base_dir / f"unique-interactions-before-first-feedContext-category_signal-{signal_code}_aggregated.tsv"

    # Write aggregated results
    with open(output_file, "w", encoding="utf-8") as f:
        # Write header with replica IDs
        replica_ids_str = ", ".join(str(r) for r in replica_ids)
        f.write(f"category\tunique_interactions_before_first_appearance [{replica_ids_str}]\n")

        # Write data for each category (sorted)
        for category in sorted(all_categories):
            # Collect counts for this category across all replicas
            counts = []
            for replica_id in replica_ids:
                count = replica_data[replica_id].get(category)
                if count is not None:
                    counts.append(str(count))
                else:
                    # Category not present for this replica (use empty or NA)
                    counts.append("NA")

            counts_str = "[" + ", ".join(counts) + "]"
            f.write(f"{category}\t{counts_str}\n")

    print(f"Results written to: {output_file}")


if __name__ == "__main__":
    main()
