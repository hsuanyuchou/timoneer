#!/usr/bin/env -S uv run --script
#
# /// script
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
# ]
# ///
"""
Plot feedContext Composition Stack Plot

Reads epoch-timestamp-feedContext-uri_{id}.tsv and generates a stack plot showing
the count of four feedContext value types over time.

Usage:
    uv run plot-stackplot-per-bot.py INPUT_TSV [OUTPUT_PNG] [--last-timepoint N]

Arguments:
    INPUT_TSV           Path to feedContext TSV (e.g., 1-interim/epoch-timestamp-feedContext-uri_bot-0-0.taipei.hsuanyuchou.net.tsv)
    OUTPUT_PNG          Output plot path (default: 3-figures/stackplot-{bot_id}.png)
    --last-timepoint N  Only consider data from T=0 to T=N (optional)
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def categorize_feedcontext(feedcontext):
    """Categorize feedContext into four major types."""
    if pd.isna(feedcontext):
        return "other"
    if feedcontext.startswith("t-") and feedcontext.endswith("-blip2"):
        return "t-*-blip2"
    elif feedcontext.startswith("nettop"):
        return "nettop*"
    elif feedcontext == "userAff":
        return "userAff"
    elif feedcontext.startswith("clusterv3:"):
        return "clusterv3:*"
    else:
        return "other"


def create_stack_plot(df, output_path, bot_id, last_timepoint=None):
    """Generate stack plot of feedContext categories over time."""
    # Categorize feedContext values
    df["category"] = df["feedContext"].apply(categorize_feedcontext)

    # Convert timestamp to datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Get unique timestamps and create timepoint mapping
    timestamps = sorted(df["timestamp"].unique())
    time_mapping = {ts: i for i, ts in enumerate(timestamps)}
    df["timepoint"] = df["timestamp"].map(time_mapping)

    # Filter by last_timepoint if specified
    if last_timepoint is not None:
        df = df[df["timepoint"] <= last_timepoint]

    # Pivot the data: Rows = timestamps, Columns = category, Values = count
    pivot_df = df.groupby(["timestamp", "category"]).size().unstack(fill_value=0)

    # Convert counts to proportions
    pivot_df = pivot_df.div(pivot_df.sum(axis=1), axis=0)

    # Ensure all four main categories exist (in desired order)
    category_order = ["t-*-blip2", "nettop*", "userAff", "clusterv3:*"]
    for cat in category_order:
        if cat not in pivot_df.columns:
            pivot_df[cat] = 0.0

    # Reorder columns
    pivot_df = pivot_df[category_order]

    # Generate the stack plot
    fig, ax = plt.subplots(figsize=(12, 6))

    # Create stack plot
    ax.stackplot(
        pivot_df.index,
        pivot_df.values.T,
        labels=pivot_df.columns,
        alpha=0.8,
    )

    # Styling
    title = f"feedContext Composition Over Time: {bot_id}"
    if last_timepoint is not None:
        title += f" (T=0 to T={last_timepoint})"
    ax.set_title(title)
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("Proportion")
    ax.set_ylim(0, 1)
    ax.tick_params(axis="x", rotation=45)

    # Reverse legend order (top-most visual layer = top-most legend item)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(
        handles[::-1],
        labels[::-1],
        loc="upper left",
        title="feedContext Category",
        fontsize="small",
    )

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    print(f"Saved stack plot to {output_path}")


def main():
    # Default paths
    script_dir = Path(__file__).parent
    project_dir = script_dir.parent
    processed_dir = project_dir / "3-figures"

    # Parse arguments
    args = sys.argv[1:]
    last_timepoint = None

    # Check for --last-timepoint flag
    if "--last-timepoint" in args:
        idx = args.index("--last-timepoint")
        if idx + 1 < len(args):
            try:
                last_timepoint = int(args[idx + 1])
                # Remove flag and value from args
                args = args[:idx] + args[idx + 2 :]
            except ValueError:
                print("Error: --last-timepoint must be followed by an integer", file=sys.stderr)
                sys.exit(1)
        else:
            print("Error: --last-timepoint requires a value", file=sys.stderr)
            sys.exit(1)

    if len(args) < 1:
        print("Error: INPUT_TSV required", file=sys.stderr)
        print(__doc__, file=sys.stderr)
        sys.exit(1)

    input_path = Path(args[0])

    # Extract bot ID from filename
    bot_id = input_path.stem.replace("epoch-timestamp-feedContext-uri_", "")

    if len(args) > 1:
        output_path = Path(args[1])
    else:
        suffix = f"-T{last_timepoint}" if last_timepoint is not None else ""
        output_path = processed_dir / f"stackplot-{bot_id}{suffix}.png"

    # Load data
    print(f"Loading data from {input_path}...")
    df = pd.read_csv(input_path, sep="\t", names=["epoch", "timestamp", "feedContext", "uri"])

    # Generate plot
    if last_timepoint is not None:
        print(f"Generating stack plot (T=0 to T={last_timepoint})...")
    else:
        print("Generating stack plot...")
    create_stack_plot(df, output_path, bot_id, last_timepoint)
    print("Done!")


if __name__ == "__main__":
    main()
