#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas"]
# ///

"""
Calculate cumulative unique feedContext set size from T=0 to t.

Reads epoch-timestamp-feedContext-uri_{handle}.tsv files and calculates
how many unique feedContexts have been seen from the start up to each timepoint.

If one handle is provided: outputs TSV with columns (epoch, feedContexts_seen)
If multiple handles: outputs TSV with columns (epoch, handle1, handle2, ...)
"""

import sys
from pathlib import Path

import pandas as pd


def calculate_cumulative_feedcontext_growth(
    input_file: str, handle: str
) -> pd.DataFrame:
    """
    Calculate cumulative unique feedContext count at each timepoint for one handle.

    Args:
        input_file: Path to epoch-timestamp-feedContext-uri_{handle}.tsv
        handle: Handle name for column naming

    Returns:
        DataFrame with columns: epoch, {handle}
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
                handle: len(seen_feedcontexts),
            }
        )

    return pd.DataFrame(epoch_results)


def main():
    if len(sys.argv) < 2:
        print(
            "Usage: calculate-feedContexts-seen-over-time.py <handle> [<handle2> ...]",
            file=sys.stderr,
        )
        print(
            "       calculate-feedContexts-seen-over-time.py public",
            file=sys.stderr,
        )
        print(
            "       calculate-feedContexts-seen-over-time.py 0 1 2 3 4",
            file=sys.stderr,
        )
        sys.exit(1)

    handles = sys.argv[1:]
    script_dir = Path(__file__).parent
    data_dir = script_dir.parent

    if len(handles) == 1:
        handle = handles[0]
        input_file = (
            data_dir / "1-interim" / f"epoch-timestamp-feedContext-uri_{handle}.tsv"
        )
        result_df = calculate_cumulative_feedcontext_growth(str(input_file), handle)
        result_df.rename(columns={handle: "feedContexts_seen"}, inplace=True)
        result_df.to_csv(sys.stdout, sep="\t", index=False, header=True)
    else:
        dfs = []
        for handle in handles:
            input_file = (
                data_dir / "1-interim" / f"epoch-timestamp-feedContext-uri_{handle}.tsv"
            )
            df = calculate_cumulative_feedcontext_growth(str(input_file), handle)
            dfs.append(df)

        result_df = dfs[0]
        for df in dfs[1:]:
            result_df = result_df.merge(df, on="epoch", how="outer")

        result_df = result_df.sort_values("epoch").reset_index(drop=True)
        result_df.to_csv(sys.stdout, sep="\t", index=False, header=True)


if __name__ == "__main__":
    main()
