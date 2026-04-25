#!/usr/bin/env -S uv run --script
#
# /// script
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
# ]
# ///
"""
Plot feedContext Composition Stack Plots for Signal Replicas

Reads all timestamp-uri-feedContext_bot-{signal}-*.tsv files for a given signal type
and generates a multi-panel stack plot showing all replicas.

Usage:
    uv run plot-composition-stackplot-replicas.py SIGNAL_TYPE [OUTPUT_PNG] [--last-timepoint N]

Arguments:
    SIGNAL_TYPE         Signal type code (e.g., "rM" for requestMore, "0" for control, "iL" for interactionLike)
    OUTPUT_PNG          Output plot path (default: figures/composition-stackplot-{signal}.png)
    --last-timepoint N  Only consider data from T=0 to T=N (optional)

Examples:
    uv run plot-composition-stackplot-replicas.py rM
    uv run plot-composition-stackplot-replicas.py 0 --last-timepoint 100
    uv run plot-composition-stackplot-replicas.py iL
"""

import sys
from pathlib import Path
from glob import glob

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


def prepare_stackplot_data(df, last_timepoint=None):
    """Prepare data for stack plot."""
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

    return pivot_df


def create_replica_stackplots(signal_files, output_path, signal_type, last_timepoint=None):
    """Generate multi-panel stack plot for all replicas."""
    n_replicas = len(signal_files)

    # Determine subplot layout (aim for 2-3 columns)
    if n_replicas <= 3:
        n_cols = n_replicas
        n_rows = 1
    elif n_replicas <= 6:
        n_cols = 3
        n_rows = 2
    else:
        n_cols = 3
        n_rows = (n_replicas + 2) // 3

    fig, axes = plt.subplots(n_rows, n_cols, figsize=(6 * n_cols, 4 * n_rows))

    # Flatten axes array for easier indexing
    if n_replicas == 1:
        axes = [axes]
    else:
        axes = axes.flatten() if n_rows > 1 or n_cols > 1 else [axes]

    # Sort files by replica number
    signal_files_sorted = sorted(signal_files)

    for idx, file_path in enumerate(signal_files_sorted):
        ax = axes[idx]

        # Extract replica ID from filename
        replica_id = Path(file_path).stem.replace("timestamp-uri-feedContext_bot-", "")

        # Load data
        df = pd.read_csv(file_path, sep="\t", names=["timestamp", "uri", "feedContext"])

        # Prepare data
        pivot_df = prepare_stackplot_data(df, last_timepoint)

        # Create stack plot
        ax.stackplot(
            pivot_df.index,
            pivot_df.values.T,
            labels=pivot_df.columns,
            alpha=0.8,
        )

        # Styling
        ax.set_title(f"{replica_id}", fontsize=10)
        ax.set_xlabel("Timestamp", fontsize=9)
        ax.set_ylabel("Proportion", fontsize=9)
        ax.set_ylim(0, 1)
        ax.tick_params(axis="x", rotation=45, labelsize=8)
        ax.tick_params(axis="y", labelsize=8)

        # Add legend only to first subplot
        if idx == 0:
            handles, labels = ax.get_legend_handles_labels()
            ax.legend(
                handles[::-1],
                labels[::-1],
                loc="upper left",
                title="feedContext",
                fontsize="small",
            )

    # Hide unused subplots
    for idx in range(n_replicas, len(axes)):
        axes[idx].set_visible(False)

    # Overall title
    title = f"feedContext Composition: Signal Type '{signal_type}' (n={n_replicas})"
    if last_timepoint is not None:
        title += f" [T=0 to T={last_timepoint}]"
    fig.suptitle(title, fontsize=14, fontweight="bold")

    plt.tight_layout(rect=[0, 0, 1, 0.97])
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    print(f"Saved replica stack plots to {output_path}")


def main():
    # Default paths
    script_dir = Path(__file__).parent
    project_dir = script_dir.parent
    interim_dir = project_dir / "1-interim"
    processed_dir = project_dir / "figures"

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
        print("Error: SIGNAL_TYPE required", file=sys.stderr)
        print(__doc__, file=sys.stderr)
        sys.exit(1)

    signal_type = args[0]

    if len(args) > 1:
        output_path = Path(args[1])
    else:
        suffix = f"-T{last_timepoint}" if last_timepoint is not None else ""
        output_path = processed_dir / f"composition-stackplot-{signal_type}{suffix}.png"

    # Find all matching TSV files
    pattern = str(interim_dir / f"timestamp-uri-feedContext_bot-{signal_type}-*.taipei.hsuanyuchou.net.tsv")
    signal_files = glob(pattern)

    if not signal_files:
        print(f"Error: No files found matching pattern: {pattern}", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(signal_files)} replica(s) for signal type '{signal_type}'")

    # Generate plot
    if last_timepoint is not None:
        print(f"Generating replica stack plots (T=0 to T={last_timepoint})...")
    else:
        print("Generating replica stack plots...")
    create_replica_stackplots(signal_files, output_path, signal_type, last_timepoint)
    print("Done!")


if __name__ == "__main__":
    main()
