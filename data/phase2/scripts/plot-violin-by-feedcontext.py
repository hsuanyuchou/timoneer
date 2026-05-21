#!/usr/bin/env -S uv run --script
# /// script
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
#   "numpy>=1.24",
#   "seaborn>=0.12",
#   "scipy>=1.10",
# ]
# ///
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.lines import Line2D
from scipy import stats

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def load_data(input_files: list[Path], score_column: str) -> pd.DataFrame:
    all_data = []

    for input_path in input_files:
        print(f"Loading data from {input_path.name}...", file=sys.stderr)
        df = pd.read_csv(
            input_path,
            sep="\t",
            header=None,
            names=[
                "epoch",
                "timestamp",
                "reqId",
                "feedContext",
                "uri",
                "haiku8",
                "haikua",
                "haikuf",
                "opus8",
                "opusa",
                "opusf",
                "gemma8",
                "gemmaa",
                "gemmaf",
            ],
        )
        df[score_column] = pd.to_numeric(df[score_column], errors="coerce")
        all_data.append(df)

    combined_df = pd.concat(all_data, ignore_index=True)
    print(
        f"Loaded {len(input_files)} files, {len(combined_df)} total observations",
        file=sys.stderr,
    )

    # Deduplicate by (feedContext, uri) taking first appearance (earliest epoch)
    combined_df = combined_df.sort_values("epoch")
    df_unique = combined_df.groupby(["feedContext", "uri"]).first().reset_index()
    print(
        f"After deduplication by (feedContext, uri): {len(df_unique)} unique post-context pairs",
        file=sys.stderr,
    )

    return df_unique


def get_top_feedcontexts(df: pd.DataFrame, top_n: int | None = None) -> list[str]:
    """Get top N most frequent feedContext values. If top_n is None, return all."""
    feedcontext_counts = df["feedContext"].value_counts()
    if top_n is None:
        top_contexts = feedcontext_counts.index.tolist()
        print(f"\nAll {len(top_contexts)} feedContext values:", file=sys.stderr)
    else:
        top_contexts = feedcontext_counts.head(top_n).index.tolist()
        print(f"\nTop {top_n} feedContext values:", file=sys.stderr)
    for i, ctx in enumerate(top_contexts, 1):
        count = feedcontext_counts[ctx]
        print(f"  {i:2d}. {ctx:30s} ({count:5d} posts)", file=sys.stderr)
    return top_contexts


def kruskal_wallis_test(df: pd.DataFrame, score_column: str, feedcontexts: list[str]):
    """Perform Kruskal-Wallis H-test across feedContext groups."""
    groups = []
    for ctx in feedcontexts:
        scores = df[df["feedContext"] == ctx][score_column].dropna()
        groups.append(scores)

    # Remove empty groups
    groups = [g for g in groups if len(g) > 0]

    if len(groups) < 2:
        print("\nKruskal-Wallis test: Not enough groups (need ≥2)", file=sys.stderr)
        return

    h_stat, p_value = stats.kruskal(*groups)
    print(f"\nKruskal-Wallis H-test:", file=sys.stderr)
    print(f"  H-statistic: {h_stat:.4f}", file=sys.stderr)
    print(f"  p-value:     {p_value:.4e}", file=sys.stderr)
    print(f"  df:          {len(groups) - 1}", file=sys.stderr)
    if p_value < 0.001:
        print(
            f"  Result:      Highly significant (p < 0.001) - alignment scores differ across feedContext",
            file=sys.stderr,
        )
    elif p_value < 0.05:
        print(
            f"  Result:      Significant (p < 0.05) - alignment scores differ across feedContext",
            file=sys.stderr,
        )
    else:
        print(
            f"  Result:      Not significant (p ≥ 0.05) - no evidence of difference",
            file=sys.stderr,
        )


def plot_violin_by_feedcontext(
    df: pd.DataFrame, score_column: str, feedcontexts: list[str], title: str
):
    # Filter to only include top feedContexts
    df_filtered = df[df["feedContext"].isin(feedcontexts)].copy()

    # Prepare plot data
    plot_data = []
    for _, row in df_filtered.iterrows():
        if pd.notna(row[score_column]):
            plot_data.append(
                {
                    "feedContext": row["feedContext"],
                    "Alignment Score": row[score_column],
                }
            )

    plot_df = pd.DataFrame(plot_data)

    # Calculate mean score and count per feedContext
    context_stats = plot_df.groupby("feedContext").agg(
        mean_score=("Alignment Score", "mean"), count=("Alignment Score", "size")
    )
    # Sort by mean score (descending), then by count (descending) for ties
    context_stats = context_stats.sort_values(
        by=["mean_score", "count"], ascending=[False, False]
    )
    feedcontext_order = context_stats.index.tolist()
    context_counts = context_stats["count"]

    fig, ax = plt.subplots(figsize=(14, 6))

    # Create violin plot
    sns.violinplot(
        data=plot_df,
        x="feedContext",
        y="Alignment Score",
        order=feedcontext_order,
        cut=0,
        inner=None,
        fill=True,
        ax=ax,
        color="steelblue",
    )

    # Update x-tick labels to include sample sizes
    xticklabels = [f"{ctx} (n = {context_counts[ctx]})" for ctx in feedcontext_order]
    ax.set_xticks(range(len(feedcontext_order)))
    ax.set_xticklabels(xticklabels)

    # Add mean lines
    line_half_width = 0.4
    for i, ctx in enumerate(feedcontext_order):
        group_data = plot_df[plot_df["feedContext"] == ctx]["Alignment Score"]
        if len(group_data) > 0:
            mean_val = group_data.mean()
            ax.plot(
                [i - line_half_width, i + line_half_width],
                [mean_val, mean_val],
                color="darkred",
                linewidth=2,
                zorder=10,
            )

    legend_elements = [
        Line2D([0], [0], color="darkred", linewidth=2, linestyle="-", label="Mean"),
    ]
    ax.legend(handles=legend_elements, loc="upper right", fontsize=12)

    ax.set_xlabel("feedContext", fontsize=14)
    ax.set_ylabel("Alignment Score", fontsize=14)
    ax.set_title(title, fontsize=18)
    ax.set_ylim(0, 1)
    ax.tick_params(axis="x", labelsize=10, rotation=90)
    ax.tick_params(axis="y", labelsize=12)
    ax.grid(True, alpha=0.3, linewidth=0.5, axis="y")

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Plot violin plots by feedContext to show alignment score distributions"
    )
    parser.add_argument(
        "input_files",
        nargs="+",
        type=Path,
        help="epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf-opus8-opusa-opusf-gemma8-gemmaa-gemmaf_{handle}.tsv",
    )
    parser.add_argument(
        "--scorer",
        required=True,
        choices=[
            "haiku8",
            "haikua",
            "haikuf",
            "opus8",
            "opusa",
            "opusf",
            "gemma8",
            "gemmaa",
            "gemmaf",
        ],
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=None,
        help="Number of top feedContext values to plot (default: all)",
    )
    parser.add_argument(
        "--title",
        type=str,
        default="Alignment Scores by feedContext",
    )
    args = parser.parse_args()

    df = load_data(args.input_files, args.scorer)
    top_contexts = get_top_feedcontexts(df, args.top_n)
    kruskal_wallis_test(df, args.scorer, top_contexts)
    plot_violin_by_feedcontext(df, args.scorer, top_contexts, args.title)
