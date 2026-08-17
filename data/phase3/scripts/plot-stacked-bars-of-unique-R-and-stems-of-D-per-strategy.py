#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pandas>=2.0",
#   "numpy>=1.24",
#   "matplotlib>=3.7",
#   "seaborn>=0.12",
# ]
# ///
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from constants import (
    KNOWN_PREF_CODES,
    KNOWN_RATINGS_TO_SCORES,
    KNOWN_STRATEGIES,
    SCORE_COLORS,
)
from matplotlib.patches import Patch

PHASE3_DIR = Path(__file__).parent.parent
HISTOGRAM_PATH = (
    PHASE3_DIR
    / "1-interim"
    / "rating-histograms-of-unique-posts-per-account-in-epochs-1-to-360.tsv"
)
OUTPUT_PATH = PHASE3_DIR / "3-figures" / f"{Path(__file__).stem}.png"

N_REPLICAS = 3

SCORE_BINS = [3, 2, 1, 0, -1, -2, -3]
SCORE_COLUMNS = {
    3: "n_pos3",
    2: "n_pos2",
    1: "n_pos1",
    0: "n_0",
    -1: "n_neg1",
    -2: "n_neg2",
    -3: "n_neg3",
}

STRATEGY_LABELS = {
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


def parse_account(account: str) -> tuple[str, str]:
    assert account.startswith("bot3-"), f"Not a bot account: {account}"
    _, assigned_prefcode, strategy, _replica = account.split("-", 3)
    return assigned_prefcode, strategy


def load_histograms(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep="\t")
    df = df[df["account"] != "public"].copy()

    parsed = df["account"].apply(parse_account)
    df["assigned_prefcode"] = [p for p, _ in parsed]
    df["strategy"] = [s for _, s in parsed]

    n_rated = df["n_total"] - df["n_missing_score"]
    for score in SCORE_BINS:
        df[f"prop_{score}"] = df[SCORE_COLUMNS[score]] / n_rated

    return df


def block_rows(
    df: pd.DataFrame, strategy: str, prefcode_scored_against: str
) -> pd.DataFrame:
    assigned_prefcode, strategy_key = prefcode_scored_against, strategy
    if strategy.startswith("0-"):
        assigned_prefcode, strategy_key = strategy.split("-")

    rows = df[
        (df["assigned_prefcode"] == assigned_prefcode)
        & (df["strategy"] == strategy_key)
        & (df["prefcode"] == prefcode_scored_against)
    ]
    assert len(rows) == N_REPLICAS, (
        f"Expected {N_REPLICAS} replicas for strategy={strategy!r} "
        f"prefcode_scored_against={prefcode_scored_against!r}, got {len(rows)}"
    )
    return rows


def strategy_bin_proportions(df: pd.DataFrame, strategy: str) -> dict[int, float]:
    block_means = {score: [] for score in SCORE_BINS}
    for pref in sorted(KNOWN_PREF_CODES):
        rows = block_rows(df, strategy, pref)
        for score in SCORE_BINS:
            block_means[score].append(rows[f"prop_{score}"].mean())
    return {score: float(np.mean(values)) for score, values in block_means.items()}


def plot_strategy_stacked_bar(
    proportions_by_strategy: dict[str, dict[int, float]],
    R_by_strategy: dict[str, float],
    output: Path,
):
    strategies = sorted(proportions_by_strategy, key=lambda s: R_by_strategy[s])
    n_strategies = len(strategies)

    fig, ax = plt.subplots(figsize=(10, 3.5))

    x = np.arange(n_strategies)
    bottoms = np.zeros(n_strategies)

    for score in SCORE_BINS:
        heights = np.array([proportions_by_strategy[s][score] for s in strategies])
        ax.bar(
            x,
            heights,
            bottom=bottoms,
            color=SCORE_COLORS[score],
            linewidth=0,
            zorder=2,
        )
        bottoms += heights

    R_strategies = np.array([R_by_strategy[s] for s in strategies])
    R_null = R_by_strategy["0-0"]
    deltas = R_strategies - R_null

    markers, stems, baseline = ax.stem(x, R_strategies, bottom=R_null, basefmt=" ")
    markers.set(color="k", markersize=5, zorder=5)
    stems.set(color="k", linewidth=1.2, zorder=4)
    baseline.set_visible(False)

    for xi, R, d in zip(x, R_strategies, deltas):
        above = d >= 0
        ax.annotate(
            rf"{d*100:+.0f}",
            xy=(xi, R),
            xytext=(0, 5 if above else -5),
            textcoords="offset points",
            ha="center",
            va="bottom" if above else "top",
            fontsize=10,
            color="k",
        )

    ax.axhline(R_null, color="k", linewidth=1, linestyle="--", zorder=3)
    ax.annotate(
        r"$R!_\textsf{Null}^{>0}$",
        xy=(0, R_null),
        xycoords=("axes fraction", "data"),
        xytext=(-6, 0),
        textcoords="offset points",
        ha="right",
        va="center",
        fontsize=10,
        annotation_clip=False,
    )

    labels = [STRATEGY_LABELS.get(s, s) for s in strategies]
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylabel("Proportion of Unique Posts", fontsize=10)
    ax.set_ylim(0, 1)
    ax.set_xlim(-0.6, n_strategies - 0.4)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.tick_params(axis="y", labelsize=10)
    ax.grid(True, axis="y", linewidth=0.5, zorder=0)

    score_to_rating = {score: label for label, score in KNOWN_RATINGS_TO_SCORES.items()}
    handles = [
        Patch(color=SCORE_COLORS[score], label=score_to_rating[score])
        for score in SCORE_BINS
    ]
    ax.legend(
        handles=handles[::-1],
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--histogram", type=Path, default=HISTOGRAM_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    args = parser.parse_args()

    df = load_histograms(args.histogram)

    proportions_by_strategy = {
        strategy: strategy_bin_proportions(df, strategy)
        for strategy in KNOWN_STRATEGIES
    }
    R_by_strategy = {
        strategy: proportions[3] + proportions[2] + proportions[1]
        for strategy, proportions in proportions_by_strategy.items()
    }

    plot_strategy_stacked_bar(proportions_by_strategy, R_by_strategy, args.output)


if __name__ == "__main__":
    main()
