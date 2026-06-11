#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
#   "seaborn>=0.12",
# ]
# ///
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def load_condition_data(files: list[Path], condition_label: str) -> pd.DataFrame:
    rows = []
    for path in files:
        df = pd.read_csv(
            path,
            sep="\t",
            header=None,
            names=[
                "epoch",
                "timestamp",
                "alignmentScore",
                "reqId",
                "feedContext",
                "uri",
                "postIndex",
            ],
        )
        df["alignmentScore"] = pd.to_numeric(df["alignmentScore"], errors="coerce")
        df = df[["alignmentScore"]].dropna()
        df["condition"] = condition_label
        rows.append(df)
    if not rows:
        return pd.DataFrame(columns=["alignmentScore", "condition"])
    return pd.concat(rows, ignore_index=True)


def plot(data: pd.DataFrame, condition_order: list[str], title: str):
    cb = sns.color_palette("colorblind")

    data = data.copy().dropna(subset=["alignmentScore", "condition"])

    fig, ax = plt.subplots(figsize=(8, 3.5))

    groups = [
        data[data["condition"] == cond]["alignmentScore"].to_numpy()
        for cond in condition_order
    ]

    parts = ax.violinplot(
        groups,
        positions=range(len(condition_order)),
        widths=0.8,
        showmedians=False,
        showextrema=False,
    )

    for i, (body, vals) in enumerate(zip(parts["bodies"], groups)):
        color = cb[i % len(cb)]
        body.set_facecolor(color)
        body.set_edgecolor(color)
        body.set_alpha(0.85)

        q1, median, q3 = (
            float(pd.Series(vals).quantile(0.25)),
            float(pd.Series(vals).quantile(0.5)),
            float(pd.Series(vals).quantile(0.75)),
        )
        # quartile lines
        ax.plot([i - 0.05, i + 0.05], [q1, q1], color="white", linewidth=1.2, zorder=5)
        ax.plot(
            [i - 0.05, i + 0.05],
            [median, median],
            color="white",
            linewidth=1.8,
            zorder=5,
        )
        ax.plot([i - 0.05, i + 0.05], [q3, q3], color="white", linewidth=1.2, zorder=5)
        ax.vlines(i, q1, q3, color="white", linewidth=1.2, zorder=5)

        mean = float(pd.Series(vals).mean())
        ax.plot([i - 0.4, i + 0.4], [mean, mean], color=color, linewidth=2, zorder=10)

    ax.set_xticks(range(len(condition_order)))
    ax.set_xticklabels(condition_order, fontsize=12)
    ax.set_xlabel("")
    ax.set_ylabel("Alignment Score", fontsize=13)
    ax.set_ylim(0, 1)
    ax.yaxis.grid(True, alpha=0.3, linewidth=0.5)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=12)
    ax.tick_params(axis="y", labelsize=11)

    from matplotlib.lines import Line2D

    mean_line = Line2D([0], [0], color="black", linewidth=2, linestyle="-")
    ax.legend(handles=[mean_line], labels=["Mean"], fontsize=11, loc="lower right")

    ax.set_title(title, fontsize=14)
    fig.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=150)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", type=str, default="")

    args, remaining = parser.parse_known_args()

    condition_file_groups: list[tuple[str, list[Path]]] = []
    i = 0
    while i < len(remaining):
        if remaining[i] == "--condition":
            cond = remaining[i + 1]
            i += 2
            files: list[Path] = []
            while i < len(remaining) and remaining[i] != "--condition":
                files.append(Path(remaining[i]))
                i += 1
            condition_file_groups.append((cond, files))
        else:
            i += 1

    assert condition_file_groups, "provide at least one --condition NAME FILE..."

    condition_order = [cg[0] for cg in condition_file_groups]
    all_dfs = []
    for cond, files in condition_file_groups:
        df = load_condition_data(files, cond)
        print(
            f"  {cond}: loaded {len(df)} rows from {len(files)} files",
            file=sys.stderr,
        )
        all_dfs.append(df)

    combined = pd.concat(all_dfs, ignore_index=True)
    plot(combined, condition_order, args.title)
