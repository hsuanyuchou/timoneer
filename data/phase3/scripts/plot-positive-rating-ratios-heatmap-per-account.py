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
RATIOS_PATH = PHASE3_DIR / "2-processed" / "positive-rating-ratios-per-account.tsv"
OUTPUT_PATH = PHASE3_DIR / "3-figures" / f"{Path(__file__).stem}.png"

PUBLIC_ACCOUNT = "public"
N_REPLICAS = 3
CENTER_ALIGNED_REPLICA = 1  # center-aligned item carries the tick label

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

    missing_cols = [p for p in PREF_CODES if p not in df.columns]
    assert not missing_cols, f"Missing preferences in {ratios_path}: {missing_cols}"

    rows = [PUBLIC_ACCOUNT] + [
        f"{c}-{replica}"
        for c in CONDITIONS
        if c != PUBLIC_ACCOUNT
        for replica in range(N_REPLICAS)
    ]
    missing_rows = [r for r in rows if r not in df.index]
    assert not missing_rows, f"Missing accounts in {ratios_path}: {missing_rows}"

    return df.loc[rows, PREF_CODES]


def cell_value(ratios: pd.DataFrame, condition: str, prefcode: str, replica: int):
    if condition == PUBLIC_ACCOUNT:
        if replica != CENTER_ALIGNED_REPLICA:
            return None
        return ratios.loc[PUBLIC_ACCOUNT, prefcode]
    return ratios.loc[f"{condition}-{replica}", prefcode]


def plot_heatmap(ratios: pd.DataFrame, output: Path) -> None:
    n_cols = len(PREF_CODES) * N_REPLICAS
    _, ax = plt.subplots(figsize=(12, 8))

    for row, condition in enumerate(CONDITIONS):
        for pref_index, prefcode in enumerate(PREF_CODES):
            for replica in range(N_REPLICAS):
                side = cell_value(ratios, condition, prefcode, replica)
                if side is None:
                    continue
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
        prefcode if replica == CENTER_ALIGNED_REPLICA else ""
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
    ax.set_title(r"Positive-Rating Ratios (side $\propto R^{>0}$)", fontsize=13, pad=12)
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
    parser.add_argument("--ratios", type=Path, default=RATIOS_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    args = parser.parse_args()

    plot_heatmap(load_ratios(args.ratios), args.output)


if __name__ == "__main__":
    main()
