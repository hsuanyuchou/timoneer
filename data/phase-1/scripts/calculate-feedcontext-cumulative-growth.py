#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas"]
# ///

"""
Calculate cumulative unique feedContext set size from T=0 to t.

Reads an epoch-timestamp-feedContext-uri_{handle}.tsv file and calculates
how many unique feedContexts have been seen from the start up to each timepoint.
Outputs a TSV with columns: epoch, timestamp, cumulative_unique_feedcontexts
"""

import sys

import pandas as pd


def calculate_cumulative_feedcontext_growth(input_file: str, output_file: str) -> None:
    """
    Calculate cumulative unique feedContext count at each timepoint.

    Args:
        input_file: Path to epoch-timestamp-feedContext-uri_{handle}.tsv
        output_file: Path to output TSV with cumulative counts
    """
    # Read input TSV
    df = pd.read_csv(
        input_file,
        sep="\t",
        header=None,
        names=["epoch", "timestamp", "feedContext", "uri"],
    )

    # Sort by epoch to ensure chronological order
    df = df.sort_values("epoch").reset_index(drop=True)

    # Calculate cumulative unique feedContexts
    seen_feedcontexts = set()
    epoch_results = []

    # Group by epoch and get the last cumulative count for each epoch
    for epoch in df["epoch"].unique():
        epoch_df = df[df["epoch"] == epoch]

        # Process all feedContexts in this epoch
        for idx, row in epoch_df.iterrows():
            feedcontext = row["feedContext"]
            if pd.notna(feedcontext) and feedcontext != "":
                seen_feedcontexts.add(feedcontext)

        # Store the cumulative count at the end of this epoch
        epoch_results.append(
            {
                "epoch": epoch,
                "timestamp": epoch_df["timestamp"].iloc[
                    -1
                ],  # Last timestamp in this epoch
                "cumulative_unique_feedcontexts": len(seen_feedcontexts),
            }
        )

    # Create output dataframe
    output_df = pd.DataFrame(epoch_results)

    # Write to output file
    output_df.to_csv(output_file, sep="\t", index=False, header=True)
    print(f"Wrote cumulative feedContext growth data to {output_file}")
    print(
        f"Final unique feedContext count: {epoch_results[-1]['cumulative_unique_feedcontexts']}"
    )


def main():
    if len(sys.argv) != 3:
        print(
            "Usage: calculate-feedcontext-cumulative-growth.py <input_tsv> <output_tsv>"
        )
        print(
            "Example: calculate-feedcontext-cumulative-growth.py epoch-timestamp-feedContext-uri_control0.tsv cumulative-growth_control0.tsv"
        )
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    calculate_cumulative_feedcontext_growth(input_file, output_file)


if __name__ == "__main__":
    main()
