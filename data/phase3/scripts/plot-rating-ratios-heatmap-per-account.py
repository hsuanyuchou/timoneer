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
    KNOWN_BASELINE_PREFIXES,
    KNOWN_PREF_CODES,
    KNOWN_RATINGS_TO_SCORES,
    KNOWN_STRATEGIES,
    SCORE_COLORS,
)
from matplotlib.patches import Patch, Rectangle

PHASE3_DIR = Path(__file__).parent.parent
HISTOGRAM_PATH = (
    PHASE3_DIR / "1-interim" / "rating-histograms-per-account-in-epochs-1-to-360.tsv"
)
OUTPUT_PATH = PHASE3_DIR / "3-figures" / f"{Path(__file__).stem}.png"

PUBLIC_ACCOUNT = "public"
N_REPLICAS = 3
CENTER_ALIGNED_REPLICA = 1  # center-aligned item carries the tick label
CELL_SIDE = 0.9

# Stacking order, top layer first.
SCORE_BINS = [-3, -2, -1, 0, 1, 2, 3]
SCORE_COLUMNS = {
    3: "n_pos3",
    2: "n_pos2",
    1: "n_pos1",
    0: "n_0",
    -1: "n_neg1",
    -2: "n_neg2",
    -3: "n_neg3",
}

PREF_CODES = sorted(KNOWN_PREF_CODES)
STRATEGIES = [s for s in KNOWN_STRATEGIES if s not in KNOWN_BASELINE_PREFIXES]
CONDITIONS = [PUBLIC_ACCOUNT, *sorted(KNOWN_BASELINE_PREFIXES), *STRATEGIES]

CONDITION_LABELS = {
    PUBLIC_ACCOUNT: "Public",
    "0-0": "Null",
    "0-rM": "rM\n" r"{\small (random)}",
    "rLN3": "rL\n" r"{\small (wide)}",
    "rLN1": "rL\n" r"{\small (wider)}",
    "rMN3": "rM\n" r"{\small (wide)}",
    "rMN1": "rM\n" r"{\small (wider)}",
    "rLrMN3": "rLrM\n" r"{\small (wide)}",
    "rLrMN1": "rLrM\n" r"{\small (wider)}",
    "all": r"{\small Cocktail}",
}


def account_for(condition: str, prefcode: str, replica: int) -> str:
    if condition == PUBLIC_ACCOUNT:
        return PUBLIC_ACCOUNT
    if condition in KNOWN_BASELINE_PREFIXES:
        return f"bot3-{condition}-{replica}"
    return f"bot3-{prefcode}-{condition}-{replica}"


def load_ratios(histogram_path: Path) -> pd.DataFrame:
    df = pd.read_csv(histogram_path, sep="\t")

    duplicated = df.duplicated(subset=["account", "prefcode"])
    assert not duplicated.any(), (
        f"Duplicate (account, prefcode) rows in {histogram_path}: "
        f"{df.loc[duplicated, ['account', 'prefcode']].to_dict('records')}"
    )

    n_rated = df["n_total"] - df["n_missing_score"]
    assert (n_rated > 0).all(), (
        f"Accounts with no rated posts in {histogram_path}: "
        f"{df.loc[n_rated <= 0, 'account'].tolist()}"
    )

    ratios = pd.DataFrame(
        {score: df[SCORE_COLUMNS[score]] / n_rated for score in SCORE_BINS}
    )
    ratios[["account", "prefcode"]] = df[["account", "prefcode"]]

    return ratios.set_index(["account", "prefcode"])


def cell_ratios(ratios: pd.DataFrame, condition: str, prefcode: str, replica: int):
    if condition == PUBLIC_ACCOUNT and replica != CENTER_ALIGNED_REPLICA:
        return None
    key = (account_for(condition, prefcode, replica), prefcode)
    assert key in ratios.index, f"Missing histogram row for {key}"
    return ratios.loc[key]


def plot_heatmap(ratios: pd.DataFrame, output: Path) -> None:
    n_cols = len(PREF_CODES) * N_REPLICAS
    _, ax = plt.subplots(figsize=(12, 8))

    for row, condition in enumerate(CONDITIONS):
        for pref_index, prefcode in enumerate(PREF_CODES):
            for replica in range(N_REPLICAS):
                cell = cell_ratios(ratios, condition, prefcode, replica)
                if cell is None:
                    continue
                col = pref_index * N_REPLICAS + replica
                # y grows downward once the axis is inverted, so the first
                # layer drawn (score -3) lands on top of the cell.
                top = row - CELL_SIDE / 2
                for score in SCORE_BINS:
                    height = CELL_SIDE * cell[score]
                    ax.add_patch(
                        Rectangle(
                            (col - CELL_SIDE / 2, top),
                            CELL_SIDE,
                            height,
                            facecolor=SCORE_COLORS[score],
                            linewidth=0,
                            zorder=3,
                        )
                    )
                    top += height

    xticklabels = [
        prefcode if replica == CENTER_ALIGNED_REPLICA else ""
        for prefcode in PREF_CODES
        for replica in range(N_REPLICAS)
    ]
    ax.set_xticks(range(n_cols), xticklabels, fontsize=10)
    ax.set_yticks(
        range(len(CONDITIONS)),
        [CONDITION_LABELS.get(c, c) for c in CONDITIONS],
        fontsize=10,
    )
    ax.set_xlim(-0.5, n_cols - 0.5)
    ax.set_ylim(-0.5, len(CONDITIONS) - 0.5)
    ax.invert_yaxis()
    ax.set_aspect("equal", "box")
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)

    score_to_rating = {score: label for label, score in KNOWN_RATINGS_TO_SCORES.items()}
    handles = [
        Patch(color=SCORE_COLORS[score], label=score_to_rating[score])
        for score in SCORE_BINS
    ]
    ax.legend(
        handles=handles,
        fontsize=10,
        ncol=len(handles),
        loc="lower center",
        bbox_to_anchor=(0.5, 1.0),
        frameon=False,
        handlelength=1.0,
        handletextpad=0.2,
        columnspacing=1,
    )

    plt.tight_layout()
    output.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output, format="png", bbox_inches="tight", dpi=300)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--histogram", type=Path, default=HISTOGRAM_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    args = parser.parse_args()

    plot_heatmap(load_ratios(args.histogram), args.output)


if __name__ == "__main__":
    main()
