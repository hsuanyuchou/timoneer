#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas"]
# ///

"""
Calculate cumulative unique feedContext set size from T=0 to t.

Reads an epoch-timestamp-feedContext-uri_{handle}.tsv file and calculates
how many unique feedContexts have been seen from the start up to each timepoint.
Outputs a TSV with columns: epoch, feedcontexts_seen
"""

import sys
from pathlib import Path

import pandas as pd


def calculate_cumulative_feedcontext_growth(input_file: str) -> None:
    """
    Calculate cumulative unique feedContext count at each timepoint.

    Args:
        input_file: Path to epoch-timestamp-feedContext-uri_{handle}.tsv
    """
    df = pd.read_csv(
        input_file,
        sep="\t",
        header=None,
        names=["epoch", "timestamp", "feedContext", "uri"],
    )

    df = df.sort_values("epoch").reset_index(drop=True)

    seen_feedcontexts = set()
    epoch_results = []

    for epoch in df["epoch"].unique():
        epoch_df = df[df["epoch"] == epoch]

        for idx, row in epoch_df.iterrows():
            feedcontext = row["feedContext"]
            if pd.notna(feedcontext) and feedcontext != "":
                seen_feedcontexts.add(feedcontext)

        epoch_results.append(
            {
                "epoch": epoch,
                "feedcontexts_seen": len(seen_feedcontexts),
            }
        )

    output_df = pd.DataFrame(epoch_results)
    output_df.to_csv(sys.stdout, sep="\t", index=False, header=True)


def main():
    if len(sys.argv) != 2:
        print(
            "Usage: calculate-feedcontexts-seen.py <handle>",
            file=sys.stderr,
        )
        print(
            "       calculate-feedcontexts-seen.py public",
            file=sys.stderr,
        )
        sys.exit(1)

    handle = sys.argv[1]

    script_dir = Path(__file__).parent
    data_dir = script_dir.parent
    input_file = (
        data_dir / "1-interim" / f"epoch-timestamp-feedContext-uri_{handle}.tsv"
    )
    calculate_cumulative_feedcontext_growth(str(input_file))


if __name__ == "__main__":
    main()
