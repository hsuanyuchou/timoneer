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

Reads timestamp-uri-feedContext_{id}.tsv and generates a stack plot showing
the count of four feedContext value types over time.

Usage:
    uv run plot-composition-stackplot.py INPUT_TSV [OUTPUT_PNG]

Arguments:
    INPUT_TSV    Path to feedContext TSV (e.g., 1-interim/timestamp-uri-feedContext_bot-0-0.taipei.hsuanyuchou.net.tsv)
    OUTPUT_PNG   Output plot path (default: 2-processed/composition-stackplot-{bot_id}.png)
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


def create_stack_plot(df, output_path, bot_id):
    """Generate stack plot of feedContext categories over time."""
    # Categorize feedContext values
    df["category"] = df["feedContext"].apply(categorize_feedcontext)

    # Convert timestamp to datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Pivot the data: Rows = timestamps, Columns = category, Values = count
    pivot_df = df.groupby(["timestamp", "category"]).size().unstack(fill_value=0)

    # Ensure all four main categories exist (in desired order)
    category_order = ["t-*-blip2", "nettop*", "userAff", "clusterv3:*"]
    for cat in category_order:
        if cat not in pivot_df.columns:
            pivot_df[cat] = 0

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
    ax.set_title(f"feedContext Composition Over Time: {bot_id}")
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("Count")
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
    processed_dir = project_dir / "2-processed"

    # Parse arguments
    if len(sys.argv) < 2:
        print("Error: INPUT_TSV required", file=sys.stderr)
        print(__doc__, file=sys.stderr)
        sys.exit(1)

    input_path = Path(sys.argv[1])

    # Extract bot ID from filename
    bot_id = input_path.stem.replace("timestamp-uri-feedContext_", "")

    if len(sys.argv) > 2:
        output_path = Path(sys.argv[2])
    else:
        output_path = processed_dir / f"composition-stackplot-{bot_id}.png"

    # Load data
    print(f"Loading data from {input_path}...")
    df = pd.read_csv(input_path, sep="\t", names=["timestamp", "uri", "feedContext"])

    # Generate plot
    print("Generating stack plot...")
    create_stack_plot(df, output_path, bot_id)
    print("Done!")


if __name__ == "__main__":
    main()
