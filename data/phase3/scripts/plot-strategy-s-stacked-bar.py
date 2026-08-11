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
"""Stacked bar chart of positive-rating ratio S_c across all signaling strategies.

Each bar shows the rating-composition breakdown (7-level score histogram) for a
strategy, averaged the same way as block-permutation-test-vs-null.py (mean over
preference blocks of the mean over replicas). Strategies are ordered by S_c
descending, matching the README results table. A black marker line traces S_c
(the top of the positive-score stack) across all bars.
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from constants import KNOWN_PREF_CODES, KNOWN_STRATEGIES, SCORE_COLORS

PHASE3_DIR = Path(__file__).parent.parent
HISTOGRAM_PATH = (
    PHASE3_DIR / "1-interim" / "epochs-1-to-360-per-account-score-histograms.tsv"
)
PERMUTATION_TEST_PATH = PHASE3_DIR / "2-processed" / "block-permutation-vs-null.tsv"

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
    "0-rM": "rM (random)",
    "rLN3": "rL (wide)",
    "rLN1": "rL (wider)",
    "rMN3": "rM (wide)",
    "rMN1": "rM (wider)",
    "rLrMN3": "rLrM (wide)",
    "rLrMN1": "rLrM (wider)",
    "all": "Cocktail",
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


def load_p_values(path: Path) -> dict[str, float]:
    df = pd.read_csv(path, sep="\t")
    return dict(zip(df["strategy"], df["p_two_sided"]))


def plot_strategy_stacked_bar(
    proportions_by_strategy: dict[str, dict[int, float]],
    s_by_strategy: dict[str, float],
    p_by_strategy: dict[str, float],
    title: str,
):
    # Highest S_c first, then reversed so it ends up plotted at the top of the
    # horizontal bar chart (matplotlib's y-axis grows upward from y=0).
    strategies = sorted(
        proportions_by_strategy, key=lambda s: s_by_strategy[s], reverse=True
    )[::-1]
    n_strategies = len(strategies)

    fig, ax = plt.subplots(figsize=(5, 8))

    y = np.arange(n_strategies)
    bar_height = 0.7
    lefts = np.zeros(n_strategies)

    for score in SCORE_BINS:
        widths = np.array([proportions_by_strategy[s][score] for s in strategies])
        ax.barh(
            y,
            widths,
            left=lefts,
            height=bar_height,
            color=SCORE_COLORS[score],
            linewidth=0,
            zorder=2,
        )
        lefts += widths

    s_values = [s_by_strategy[s] for s in strategies]
    ax.plot(s_values, y, color="k", linewidth=1.5, zorder=3)
    ax.scatter(s_values, y, color="k", s=25, zorder=4)
    for yi, s in zip(y, s_values):
        ax.annotate(
            rf"{s * 100:.2f}\%",
            xy=(s, yi),
            xytext=(6, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=14,
            color="k",
        )
    ax.plot([], [], color="k", linewidth=1.5, label="Positive Rating Ratio")

    s_null = s_by_strategy["0-0"]
    ax.axvline(s_null, ymin=0, ymax=1, color="k", linewidth=1, linestyle="--", zorder=3)

    labels = [STRATEGY_LABELS.get(s, s) for s in strategies]
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=14)
    ax.set_xlabel("Proportion of Posts", fontsize=14)
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.6, n_strategies - 0.4)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.tick_params(axis="x", labelsize=14)
    ax.grid(True, axis="x", alpha=0.5, linewidth=0.5, zorder=0)
    ax.set_title(title, fontsize=18)

    p_labels = [
        f"{p_by_strategy[s]:.4f}" if s in p_by_strategy else "-" for s in strategies
    ]
    ax_p = ax.twinx()
    ax_p.set_yticks(y)
    ax_p.set_yticklabels(p_labels, fontsize=14)
    ax_p.set_ylim(ax.get_ylim())
    ax_p.set_ylabel("Two-sided $p$-value (vs. Null)", fontsize=14)

    # from constants import KNOWN_RATINGS_TO_SCORES
    #
    # for label, score in KNOWN_RATINGS_TO_SCORES.items():
    #     ax.barh(0, 0, color=SCORE_COLORS[score], label=label)
    # handles, labels_ = ax.get_legend_handles_labels()
    # ax.legend(
    #     handles,
    #     labels_,
    #     fontsize=14,
    #     loc="center left",
    #     bbox_to_anchor=(1.01, 0.5),
    # )

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--histogram", type=Path, default=HISTOGRAM_PATH)
    parser.add_argument("--permutation-test", type=Path, default=PERMUTATION_TEST_PATH)
    parser.add_argument("--title", type=str, default="Post Alignment by Strategy")
    args = parser.parse_args()

    df = load_histograms(args.histogram)
    p_by_strategy = load_p_values(args.permutation_test)

    proportions_by_strategy = {
        strategy: strategy_bin_proportions(df, strategy)
        for strategy in KNOWN_STRATEGIES
    }
    s_by_strategy = {
        strategy: proportions[3] + proportions[2] + proportions[1]
        for strategy, proportions in proportions_by_strategy.items()
    }

    plot_strategy_stacked_bar(
        proportions_by_strategy, s_by_strategy, p_by_strategy, args.title
    )


if __name__ == "__main__":
    main()
