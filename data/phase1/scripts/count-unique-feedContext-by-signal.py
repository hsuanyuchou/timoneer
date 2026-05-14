#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas"]
# ///
"""
Count unique feedContext values seen by each signal group.

Reads epoch-timestamp-feedContext-uri TSV files from interim directory and counts
the unique feedContext values observed by each signal type. Outputs a Markdown
table showing which feedContext types appear in each signal group's feeds.

Output columns:
- signal group: Signal type name
- t-*-blip2: Topic-based contexts (t-art-blip2, t-pets-blip2, etc.)
- nettop: Network topology signal
- userAff: User affinity signal
- clusterv3:*: Cluster-based signals

Usage:
    ./count-unique-feedContext-by-signal.py
"""

import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

# Import from data_utils
sys.path.insert(0, str(Path(__file__).parent))
from data_utils import SIGNAL_MAP, load_tsv_file


def extract_feedcontext_categories(feedcontext_value):
    """
    Categorize feedContext values into major types.

    Returns tuple of (category, value) where category is one of:
    - 't-blip2' for topic-based contexts
    - 'nettop' for network topology
    - 'userAff' for user affinity
    - 'clusterv3' for cluster-based
    - 'other' for unknown types
    """
    if feedcontext_value.startswith("t-") and feedcontext_value.endswith("-blip2"):
        return ("t-blip2", feedcontext_value)
    if feedcontext_value == "nettop":
        return ("nettop", feedcontext_value)
    if feedcontext_value == "userAff":
        return ("userAff", feedcontext_value)
    if feedcontext_value.startswith("clusterv3:"):
        return ("clusterv3", feedcontext_value)
    return ("other", feedcontext_value)


def main():
    # Find interim directory
    script_dir = Path(__file__).parent
    interim_dir = script_dir.parent / "1-interim"

    if not interim_dir.exists():
        print(f"Error: interim directory not found: {interim_dir}", file=sys.stderr)
        sys.exit(1)

    # Collect all unique feedContext values per signal type
    signal_feedcontexts = defaultdict(set)

    # Process public feed file first
    public_filepath = interim_dir / "epoch-timestamp-feedContext-uri_public.tsv"
    if public_filepath.exists():
        df = load_tsv_file(public_filepath)
        if df is not None and len(df) > 0:
            unique_contexts = df["feedContext"].unique()
            signal_feedcontexts["public"].update(unique_contexts)

    # Process all bot files
    for signal_code, signal_name in SIGNAL_MAP.items():
        for replica in range(5):
            pattern = f"epoch-timestamp-feedContext-uri_bot-{signal_code}-{replica}.taipei.hsuanyuchou.net.tsv"
            filepath = interim_dir / pattern

            if not filepath.exists():
                continue

            df = load_tsv_file(filepath)
            if df is None or len(df) == 0:
                continue

            # Add all unique feedContext values to this signal's set
            unique_contexts = df["feedContext"].unique()
            signal_feedcontexts[signal_name].update(unique_contexts)

    # Categorize all unique feedContext values across all signals
    all_feedcontexts = set()
    for contexts in signal_feedcontexts.values():
        all_feedcontexts.update(contexts)

    # Group feedContexts by category
    categories = defaultdict(list)
    for fc in sorted(all_feedcontexts):
        category, value = extract_feedcontext_categories(fc)
        categories[category].append(value)

    # Sort categories and values
    category_order = ["t-blip2", "nettop", "userAff", "clusterv3", "other"]
    for cat in categories:
        categories[cat] = sorted(categories[cat])

    # Build markdown table
    # Header row: Signal | t-*-blip2 | nettop | userAff | clusterv3:* | other
    header_parts = ["Signal"]
    for cat in category_order:
        if cat in categories and len(categories[cat]) > 0:
            if cat == "t-blip2":
                header_parts.append("t-*-blip2")
            elif cat == "clusterv3":
                header_parts.append("clusterv3:*")
            else:
                header_parts.append(cat)

    print("| " + " | ".join(header_parts) + " |")
    print("| " + " | ".join(["---"] * len(header_parts)) + " |")

    # Data rows: one per signal type (public first, then control, then experimental)
    signal_order = [
        "public",
        "control",
        "requestLess",
        "requestMore",
        "clickthroughItem",
        "clickthroughAuthor",
        "clickthroughReposter",
        "clickthroughEmbed",
        "interactionSeen",
        "interactionLike",
        "interactionRepost",
        "interactionReply",
        "interactionQuote",
        "interactionShare",
    ]

    for signal_name in signal_order:
        if signal_name not in signal_feedcontexts:
            continue

        contexts = signal_feedcontexts[signal_name]
        row_parts = [signal_name]

        for cat in category_order:
            if cat not in categories or len(categories[cat]) == 0:
                continue

            # Count how many feedContexts in this category appear in this signal
            cat_contexts = [fc for fc in categories[cat] if fc in contexts]
            count = len(cat_contexts)

            if count == 0:
                row_parts.append("0")
            else:
                # Show count with specific values in tooltip/hover
                row_parts.append(str(count))

        print("| " + " | ".join(row_parts) + " |")


if __name__ == "__main__":
    main()
