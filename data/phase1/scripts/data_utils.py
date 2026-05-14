"""
Phase 1 ANOSIM Analysis: Shared Utilities and Constants

This is a library module, not an executable script.

Provides reusable constants and data loading functions for ANOSIM analyses.

Constants:
- SIGNAL_MAP: Mapping from signal codes to full names
- CONTROL_SIGNALS: Control group signal codes
- EXPERIMENTAL_SIGNALS: Experimental signal codes

Functions:
- load_tsv_file(): Load processed TSV files
- extract_feedcontext_proportions(): Compute feedContext proportions
- get_feedcontext_at_timepoint(): Get snapshot at specific timepoint
- load_all_bot_data(): Load all bot TSV files from processed directory
"""

import sys
from pathlib import Path

import pandas as pd

# Signal type mappings (from Phase 1 design)
SIGNAL_MAP = {
    "0": "control",
    "rL": "requestLess",
    "rM": "requestMore",
    "cI": "clickthroughItem",
    "cA": "clickthroughAuthor",
    "cR": "clickthroughReposter",
    "cE": "clickthroughEmbed",
    "iS": "interactionSeen",
    "iL": "interactionLike",
    "iR": "interactionRepost",
    "iC": "interactionReply",
    "iQ": "interactionQuote",
    "iX": "interactionShare",
}

CONTROL_SIGNALS = ["0"]
EXPERIMENTAL_SIGNALS = [
    "rL",
    "rM",
    "cI",
    "cA",
    "cR",
    "cE",
    "iS",
    "iL",
    "iR",
    "iC",
    "iQ",
    "iX",
]


def load_tsv_file(filepath):
    """Load a processed TSV file with epoch, timestamp, feedContext, postUri."""
    try:
        df = pd.read_csv(
            filepath, sep="\t", names=["epoch", "timestamp", "feedContext", "postUri"]
        )
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        return df
    except Exception as e:
        print(f"Warning: Failed to load {filepath}: {e}", file=sys.stderr)
        return None


def extract_feedcontext_proportions(df, time_window=None):
    """
    Extract feedContext proportions from a dataframe.

    Args:
        df: DataFrame with columns [epoch, timestamp, feedContext, postUri]
        time_window: Optional tuple (start_time, end_time) to filter data

    Returns:
        Series with feedContext as index and proportions as values
    """
    if time_window:
        start_time, end_time = time_window
        df = df[(df["timestamp"] >= start_time) & (df["timestamp"] <= end_time)]

    if len(df) == 0:
        return pd.Series(dtype=float)

    counts = df["feedContext"].value_counts()
    proportions = counts / counts.sum()
    return proportions


def get_feedcontext_at_timepoint(df, time_index):
    """
    Get feedContext proportions at a specific time index (0-indexed).
    Assumes each feed request creates ~30 posts (1 snapshot).

    Args:
        df: DataFrame sorted by timestamp
        time_index: Time point index (0 = first feed, 1 = second feed, etc.)

    Returns:
        Series with feedContext proportions for that time point
    """
    timestamps = sorted(df["timestamp"].unique())

    if time_index >= len(timestamps):
        return pd.Series(dtype=float)

    target_time = timestamps[time_index]
    snapshot = df[df["timestamp"] == target_time]

    if len(snapshot) == 0:
        return pd.Series(dtype=float)

    counts = snapshot["feedContext"].value_counts()
    proportions = counts / counts.sum()
    return proportions


def load_all_bot_data(interim_dir):
    """
    Load all bot TSV files from interim data directory.

    Args:
        interim_dir: Path to directory containing epoch-timestamp-feedContext-uri_bot-*.tsv files

    Returns:
        dict: {signal_code: {replica_id: DataFrame}}
    """
    from collections import defaultdict

    interim_path = Path(interim_dir)
    bot_data = defaultdict(dict)

    for signal in ["0"] + EXPERIMENTAL_SIGNALS:
        for replica in range(5):
            pattern = f"epoch-timestamp-feedContext-uri_bot-{signal}-{replica}.taipei.hsuanyuchou.net.tsv"
            filepath = interim_path / pattern

            if filepath.exists():
                df = load_tsv_file(filepath)
                if df is not None and len(df) > 0:
                    bot_data[signal][replica] = df
                    print(
                        f"Loaded {signal}-{replica}: {len(df)} posts across {df['timestamp'].nunique()} time points"
                    )

    return bot_data
