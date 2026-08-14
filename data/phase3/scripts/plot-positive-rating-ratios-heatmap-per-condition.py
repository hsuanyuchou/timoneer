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
RATIOS_PATH = PHASE3_DIR / "2-processed" / "positive-rating-ratios-per-condition.tsv"
OUTPUT_PATH = PHASE3_DIR / "3-figures" / f"{Path(__file__).stem}.png"

PUBLIC_ACCOUNT = "public"

PREF_CODES = sorted(KNOWN_PREF_CODES)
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


def load_ratios(ratios_path: Path) -> pd.DataFrame:
    df = pd.read_csv(ratios_path, sep="\t", index_col=0)

    missing_rows = [c for c in CONDITIONS if c not in df.index]
    assert not missing_rows, f"Missing conditions in {ratios_path}: {missing_rows}"

    missing_cols = [p for p in PREF_CODES if p not in df.columns]
    assert not missing_cols, f"Missing preferences in {ratios_path}: {missing_cols}"

    ratios = df.loc[CONDITIONS, PREF_CODES]
    ratios.index.name = ""
    return ratios


def plot_heatmap(means: pd.DataFrame, output: Path) -> None:
    _, ax = plt.subplots(figsize=(5.0, 8.5))

    for row, condition in enumerate(means.index):
        for col, prefcode in enumerate(means.columns):
            side = means.loc[condition, prefcode]
            ax.add_patch(
                Rectangle(
                    (col - side / 2, row - side / 2),
                    side,
                    side,
                    facecolor=C_GREEN,
                    zorder=3,
                )
            )

    ax.set_xticks(range(len(means.columns)), means.columns, fontsize=9)
    ax.set_yticks(
        range(len(means.index)),
        [CONDITION_LABELS.get(c, c) for c in means.index],
        fontsize=9,
    )
    ax.set_xlim(-0.5, len(means.columns) - 0.5)
    ax.set_ylim(-0.5, len(means.index) - 0.5)
    ax.invert_yaxis()
    ax.set_aspect("equal", "box")
    ax.set_title(r"Positive-Rating Ratios (side $\propto R^{>0}$)", fontsize=13, pad=12)
    ax.tick_params(length=0)
    ax.grid(True, color="#eee", zorder=0)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout()
    plt.savefig(output, format="png", bbox_inches="tight", dpi=300)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ratios", type=Path, default=RATIOS_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument(
        "--sort",
        action="store_true",
        help="order rows by mean R over preferences instead of by design order",
    )
    args = parser.parse_args()

    means = load_ratios(args.ratios)
    if args.sort:
        means = means.loc[means.mean(axis=1).sort_values(ascending=False).index]
    plot_heatmap(means, args.output)


if __name__ == "__main__":
    main()
