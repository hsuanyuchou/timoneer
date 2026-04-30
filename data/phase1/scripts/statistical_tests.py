"""
Multivariate Composition Tests (ANOSIM + PERMANOVA)

This is a library module, not an executable script.

Provides unified interface for building composition matrices and running
multivariate tests (ANOSIM and PERMANOVA) on bot feed composition data.

Functions:
- build_composition_matrix(): Build composition matrix for analysis
- compute_composition_tests(): Compute both ANOSIM and PERMANOVA (efficient)
- compute_anosim_for_composition(): Compute ANOSIM only
- compute_permanova_for_composition(): Compute PERMANOVA only
"""

import sys
from pathlib import Path

import pandas as pd

# Import local utilities
sys.path.insert(0, str(Path(__file__).parent))
from data_utils import extract_feedcontext_proportions, get_feedcontext_at_timepoint


def build_composition_matrix(
    bot_data,
    control_signals,
    exp_signal,
    mode="aggregated",
    time_index=None,
    time_window=None,
):
    """
    Build composition matrix for multivariate analysis.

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


def compute_anosim_for_composition(comp_df, grouping, permutations=9999, seed=42):
    """
    Compute ANOSIM on a composition matrix.

    Args:
        comp_df: DataFrame with samples as rows, feedContexts as columns
        grouping: List of group labels (same length as comp_df rows)
        permutations: Number of permutations for p-value estimation (default: 9999)
        seed: Random seed for reproducibility (default: 42)

    Returns:
        dict: ANOSIM result with keys ['test statistic', 'p-value', 'number of permutations']
    """
    import numpy as np
    from skbio.diversity import beta_diversity
    from skbio.stats.distance import anosim

    # Set random seed for reproducibility
    np.random.seed(seed)

    bc_dist = beta_diversity("braycurtis", comp_df.values, ids=comp_df.index)
    result = anosim(bc_dist, grouping, permutations=permutations)

    # Add metadata about permutations
    result["number of permutations"] = permutations
    result["random seed"] = seed

    return result


def compute_permanova_for_composition(comp_df, grouping, permutations=9999, seed=42):
    """
    Compute PERMANOVA on a composition matrix.

    Args:
        comp_df: DataFrame with samples as rows, feedContexts as columns
        grouping: List of group labels (same length as comp_df rows)
        permutations: Number of permutations for p-value estimation (default: 9999)
        seed: Random seed for reproducibility (default: 42)

    Returns:
        dict: PERMANOVA result with keys ['test statistic', 'p-value', 'number of permutations']
    """
    import numpy as np
    from skbio.diversity import beta_diversity
    from skbio.stats.distance import permanova

    # Set random seed for reproducibility
    np.random.seed(seed)

    bc_dist = beta_diversity("braycurtis", comp_df.values, ids=comp_df.index)
    result = permanova(bc_dist, grouping, permutations=permutations)

    # Add metadata about permutations
    result["number of permutations"] = permutations
    result["random seed"] = seed

    return result


def compute_composition_tests(comp_df, grouping, permutations=9999, seed=42):
    """
    Compute both ANOSIM and PERMANOVA efficiently (shares distance matrix computation).

    This is more efficient than calling compute_anosim_for_composition() and
    compute_permanova_for_composition() separately, as the Bray-Curtis distance
    matrix is computed only once.

    Args:
        comp_df: DataFrame with samples as rows, feedContexts as columns
        grouping: List of group labels (same length as comp_df rows)
        permutations: Number of permutations for p-value estimation (default: 9999)
        seed: Random seed for reproducibility (default: 42)

    Returns:
        dict: Combined results with keys:
            - 'anosim_R': ANOSIM R statistic
            - 'anosim_p': ANOSIM p-value
            - 'permanova_F': PERMANOVA pseudo-F statistic
            - 'permanova_p': PERMANOVA p-value
            - 'n_permutations': Number of permutations used
            - 'random_seed': Random seed used
    """
    import numpy as np
    from skbio.diversity import beta_diversity
    from skbio.stats.distance import anosim, permanova

    # Set random seed for reproducibility
    np.random.seed(seed)

    # Compute Bray-Curtis distance matrix once
    bc_dist = beta_diversity("braycurtis", comp_df.values, ids=comp_df.index)

    # Run ANOSIM
    np.random.seed(seed)  # Reset seed for ANOSIM
    anosim_result = anosim(bc_dist, grouping, permutations=permutations)

    # Run PERMANOVA
    np.random.seed(seed)  # Reset seed for PERMANOVA (same permutations)
    permanova_result = permanova(bc_dist, grouping, permutations=permutations)

    # Combine results
    return {
        "anosim_R": anosim_result["test statistic"],
        "anosim_p": anosim_result["p-value"],
        "permanova_F": permanova_result["test statistic"],
        "permanova_p": permanova_result["p-value"],
        "n_permutations": permutations,
        "random_seed": seed,
    }
