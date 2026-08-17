#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
#   "seaborn>=0.12",  # via constants, plotting
#   "scipy>=1.10",  # via plotting
# ]
# ///
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotting  # noqa: F401  -- sets usetex rcParams
from constants import (
    C_GREEN,
    KNOWN_BASELINE_PREFIXES,
    KNOWN_PREF_CODES,
    KNOWN_STRATEGIES,
)
from matplotlib.patches import Rectangle

PHASE3_DIR = Path(__file__).parent.parent
HISTOGRAMS_PATH = (
    PHASE3_DIR
    / "1-interim"
    / "rating-histograms-of-unique-posts-per-account-in-epochs-1-to-360.tsv"
)
OUTPUT_PATH = PHASE3_DIR / "3-figures" / f"{Path(__file__).stem}.png"

POSITIVE_COLUMNS = ["n_pos1", "n_pos2", "n_pos3"]
TOTAL_COLUMN = "n_total"
MISSING_COLUMN = "n_missing_score"

PUBLIC_ACCOUNT = "public"
ACCOUNT_PREFIX = "bot3-"
N_REPLICAS = 3
CENTERED_REPLICA = 1  # center align tick labels
LEFTMOST_REPLICA = 0  # left align the Public cell

PREF_CODES = sorted(KNOWN_PREF_CODES)
LEFTMOST_PREF_CODE = "E0"  # left align the baseline cells
STRATEGIES = [s for s in KNOWN_STRATEGIES if s not in KNOWN_BASELINE_PREFIXES]
CONDITIONS = [PUBLIC_ACCOUNT, *sorted(KNOWN_BASELINE_PREFIXES), *STRATEGIES]

CONDITION_LABELS = {
    PUBLIC_ACCOUNT: "Public",
    "0-0": "Null",
    "0-rM": r"rM {\small (random)}",
    "rLN3": r"rL {\small (wide)}",
    "rLN1": r"rL {\small (wider)}",
    "rMN3": r"rM {\small (wide)}",
    "rMN1": r"rM {\small (wider)}",
    "rLrMN3": r"rLrM {\small (wide)}",
    "rLrMN1": r"rLrM {\small (wider)}",
    "all": r"{\small Cocktail}",
}


def load_ratios(histograms_path: Path) -> pd.Series:
    df = pd.read_csv(histograms_path, sep="\t")
    required = [*POSITIVE_COLUMNS, TOTAL_COLUMN, MISSING_COLUMN]
    missing_cols = [c for c in required if c not in df.columns]
    assert not missing_cols, f"Missing columns in {histograms_path}: {missing_cols}"
    df["account"] = df["account"].str.removeprefix(ACCOUNT_PREFIX)
    n_rated = df[TOTAL_COLUMN] - df[MISSING_COLUMN]
    assert (n_rated > 0).all(), f"Account with no rated posts in {histograms_path}"
    df["ratio"] = df[POSITIVE_COLUMNS].sum(axis=1) / n_rated
    ratios = df.set_index(["account", "prefcode"])["ratio"]
    assert ratios.index.is_unique, f"Duplicate (account, prefcode) in {histograms_path}"
    return ratios


def cell_account(condition: str, prefcode: str, replica: int) -> str | None:
    if condition == PUBLIC_ACCOUNT:
        if replica != LEFTMOST_REPLICA:
            return None
        return PUBLIC_ACCOUNT
    if condition in KNOWN_BASELINE_PREFIXES:
        return f"{condition}-{replica}"
    return f"{prefcode}-{condition}-{replica}"


def plot_heatmap(ratios: pd.Series, output: Path) -> None:
    n_cols = len(PREF_CODES) * N_REPLICAS
    _, ax = plt.subplots(figsize=(12, 8))

    for row, condition in enumerate(CONDITIONS):
        for pref_index, prefcode in enumerate(PREF_CODES):
            for replica in range(N_REPLICAS):
                account = cell_account(condition, prefcode, replica)
                if account is None:
                    continue
                assert (account, prefcode) in ratios.index, f"Missing: {account}"
                side = ratios.loc[(account, prefcode)]
                col = pref_index * N_REPLICAS + replica
                ax.add_patch(
                    Rectangle(
                        (col - side / 2, row - side / 2),
                        side,
                        side,
                        facecolor=C_GREEN,
                        zorder=3,
                    )
                )

    xticklabels = [
        prefcode if replica == CENTERED_REPLICA else ""
        for prefcode in PREF_CODES
        for replica in range(N_REPLICAS)
    ]
    ax.set_xticks(range(n_cols), xticklabels, fontsize=9)
    ax.set_yticks(
        range(len(CONDITIONS)),
        [CONDITION_LABELS.get(c, c) for c in CONDITIONS],
        fontsize=9,
    )
    ax.set_xlim(-0.5, n_cols - 0.5)
    ax.set_ylim(-0.5, len(CONDITIONS) - 0.5)
    ax.invert_yaxis()
    ax.set_aspect("equal", "box")
    ax.set_title(
        r"Positively Rated Unique Post Ratio (side $\propto N_a^{>0} / N_a$)",
        fontsize=13,
        pad=12,
    )
    ax.tick_params(length=0)
    ax.grid(True, color="#eee", zorder=0)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout()
    output.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output, format="png", bbox_inches="tight", dpi=300)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--histograms", type=Path, default=HISTOGRAMS_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    args = parser.parse_args()

    plot_heatmap(load_ratios(args.histograms), args.output)


if __name__ == "__main__":
    main()
