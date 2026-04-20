"""
ANOSIM Composition Matrix Builder

This is a library module, not an executable script.

Provides unified interface for building composition matrices from bot data.

Functions:
- build_composition_matrix(): Build composition matrix for ANOSIM
- compute_anosim_for_composition(): Compute ANOSIM on a composition matrix
"""

import sys
from pathlib import Path

import pandas as pd

# Import local utilities
sys.path.insert(0, str(Path(__file__).parent))
from anosim_lib import extract_feedcontext_proportions, get_feedcontext_at_timepoint


def build_composition_matrix(
    bot_data,
    control_signals,
    exp_signal,
    mode="aggregated",
    time_index=None,
    time_window=None,
):
    """
    Build composition matrix for ANOSIM analysis.

    Args:
        bot_data: Dict of {signal: {replica: DataFrame}}
        control_signals: List of control signal codes
        exp_signal: Experimental signal code to compare against control
        mode: One of ["aggregated", "snapshot", "cumulative"]
        time_index: For snapshot mode, which timepoint to extract
        time_window: For aggregated/cumulative, tuple of (start_idx, end_idx)
                    For cumulative, end_idx represents "T=0 to T=end_idx"

    Returns:
        tuple: (comp_df, grouping, sample_ids) or (None, None, None) if insufficient samples
    """
    compositions = []
    grouping = []
    sample_ids = []

    # Add control samples
    for replica, df in bot_data.get(control_signals[0], {}).items():
        props = _extract_proportions(df, mode, time_index, time_window)
        if len(props) > 0:
            compositions.append(props)
            grouping.append("control")
            sample_ids.append(f"control-{replica}")

    # Add experimental signal samples
    for replica, df in bot_data.get(exp_signal, {}).items():
        props = _extract_proportions(df, mode, time_index, time_window)
        if len(props) > 0:
            compositions.append(props)
            grouping.append(exp_signal)
            sample_ids.append(f"{exp_signal}-{replica}")

    # Validate minimum sample count
    if len(compositions) < 6:  # Need at least 3 per group
        return None, None, None

    # Create composition matrix
    comp_df = pd.DataFrame(compositions, index=sample_ids).fillna(0)

    return comp_df, grouping, sample_ids


def _extract_proportions(df, mode, time_index, time_window):
    """Helper to extract proportions based on mode."""
    if mode == "snapshot":
        return get_feedcontext_at_timepoint(df, time_index)

    elif mode in ["aggregated", "cumulative"]:
        if time_window is not None:
            start_idx, end_idx = time_window
            timestamps = sorted(df["timestamp"].unique())
            if mode == "cumulative":
                # Cumulative: T=0 to T=end_idx
                valid_timestamps = timestamps[: end_idx + 1]
            else:
                # Aggregated: specific window
                valid_timestamps = timestamps[start_idx:end_idx]
            df_windowed = df[df["timestamp"].isin(valid_timestamps)]
            return extract_feedcontext_proportions(df_windowed)
        else:
            return extract_feedcontext_proportions(df)

    return pd.Series(dtype=float)


def compute_anosim_for_composition(comp_df, grouping):
    """
    Compute ANOSIM on a composition matrix.

    Args:
        comp_df: DataFrame with samples as rows, feedContexts as columns
        grouping: List of group labels (same length as comp_df rows)

    Returns:
        dict: ANOSIM result with keys ['test statistic', 'p-value']
    """
    from skbio.diversity import beta_diversity
    from skbio.stats.distance import anosim

    bc_dist = beta_diversity("braycurtis", comp_df.values, ids=comp_df.index)
    return anosim(bc_dist, grouping, permutations=999)
