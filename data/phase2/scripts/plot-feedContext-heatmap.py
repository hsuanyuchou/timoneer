#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
#   "seaborn>=0.12",
#   "numpy>=1.24",
# ]
# ///
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

CONDITION_ORDER = [
    ("0", "0"),
    ("0", "rM"),
    ("8", "rM"),
    ("8", "iL"),
    ("8", "iR"),
    ("8", "iC"),
    ("8", "iQ"),
    ("8", "iX"),
    ("a", "rM"),
    ("a", "iL"),
    ("a", "iR"),
    ("a", "iC"),
    ("a", "iQ"),
    ("a", "iX"),
    ("f", "rM"),
    ("f", "iL"),
    ("f", "iR"),
    ("f", "iC"),
    ("f", "iQ"),
    ("f", "iX"),
]


def categorize_fc(fc: str) -> tuple:
    if fc == "nettop":
        return (0, fc)
    if fc == "userAff":
        return (1, fc)
    if fc.startswith("t-art"):  # in public feeds
        return (2.001, fc)
    if fc.startswith("t-books"):
        return (2.002, fc)
    if fc.startswith("t-nature"):
        return (2.003, fc)
    if fc.startswith("t-news"):
        return (2.004, fc)
    if fc.startswith("t-pets"):
        return (2.005, fc)
    if fc.startswith("t-photography"):
        return (2.006, fc)
    if fc.startswith("t-sports"):
        return (2.007, fc)
    if fc.startswith("t-politics"):  # high for P8
        return (2.081, fc)
    if fc.startswith("t-science"):
        return (2.082, fc)
    if fc.startswith("t-tech"):
        return (2.083, fc)
    if fc.startswith("t-music"):  # high for P10
        return (2.101, fc)
    if fc.startswith("t-gaming"):  # high for P15
        return (2.151, fc)
    if fc.startswith("t-dev"):
        return (2.152, fc)
    if fc.startswith("t-fanart"):
        return (2.153, fc)
    if fc.startswith("t-"):
        return (2.999, fc)
    if fc.startswith("ner:"):
        return (3, fc)
    if fc.startswith("ub:"):
        return (4, fc)
    if fc.startswith("clusterv3:"):
        return (5, int(fc.split(":")[1]))
    return (-1, fc)


def category_of(fc: str) -> str:
    if fc.startswith("clusterv3:"):
        return "clusterv3"
    if fc.startswith("ner:"):
        return "ner"
    if fc == "nettop":
        return "nettop"
    if fc.startswith("t-"):
        return "t-*-blip2*"
    if fc.startswith("ub:"):
        return "ub"
    if fc == "userAff":
        return "userAff"
    return "other"


def account_label(path: Path) -> str:
    name = path.stem.split("_", 1)[1]
    name = name.split(".")[0] if "." in name else name
    if name == "public":
        return "public"
    parts = name.split("-")  # bot, pref, signal, replica
    return f"{parts[1]}-{parts[2]}-{parts[3]}"


def load_freq(path: Path) -> pd.Series:
    df = pd.read_csv(
        path,
        sep="\t",
        header=None,
        names=["epoch", "timestamp", "reqId", "feedContext", "uri"],
        dtype=str,
    )
    df = df.dropna(subset=["feedContext"])
    total = len(df)
    if total == 0:
        return pd.Series(dtype=float)
    return df["feedContext"].value_counts() / total


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--clusterv3-only", action="store_true")
    group.add_argument("--no-clusterv3", action="store_true")
    args = parser.parse_args()

    data_dir = Path(__file__).parent.parent / "1-interim"
    feed_files = sorted(data_dir.glob("epoch-timestamp-reqId-feedContext-uri_*.tsv"))
    print(f"Found {len(feed_files)} feed TSVs", file=sys.stderr)

    freq_by_account = {account_label(p): load_freq(p) for p in feed_files}
    matrix = pd.DataFrame(freq_by_account).fillna(0.0)

    # Filter rows by flag
    if args.clusterv3_only:
        matrix = matrix.loc[[fc for fc in matrix.index if fc.startswith("clusterv3:")]]
    elif args.no_clusterv3:
        matrix = matrix.loc[
            [fc for fc in matrix.index if not fc.startswith("clusterv3:")]
        ]

    # Sort feedContext rows by category then within-category
    sorted_fc = sorted(matrix.index, key=categorize_fc)
    matrix = matrix.loc[sorted_fc]

    # Sort account columns: public first, then by CONDITION_ORDER × replicas 0-4
    col_order = []
    if "public" in matrix.columns:
        col_order.append("public")
    for pref, cond in CONDITION_ORDER:
        for replica in range(5):
            label = f"{pref}-{cond}-{replica}"
            if label in matrix.columns:
                col_order.append(label)
    for c in matrix.columns:
        if c not in col_order:
            col_order.append(c)
    matrix = matrix[col_order]

    print(f"Matrix shape: {matrix.shape}  (feedContexts × accounts)", file=sys.stderr)

    # Compute horizontal separator positions (between feedContext categories)
    categories = [category_of(fc) for fc in matrix.index]
    h_lines = [
        i for i in range(1, len(categories)) if categories[i] != categories[i - 1]
    ]

    # Compute vertical separator positions (after public, then every 5 bots)
    v_lines = []
    if "public" in col_order:
        v_lines.append(1)
    for i in range(6, len(col_order), 5):
        v_lines.append(i)

    n_rows, n_cols = matrix.shape
    cell_size = 0.04  # inches per cell — equal for both axes → square cells
    fig_h = n_rows * cell_size + 3
    fig_w = n_cols * cell_size + 3
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))

    cmap = sns.color_palette("crest", as_cmap=True)
    cmap.set_under("white")

    data = matrix.values
    vmax = float(np.nanmax(data))

    im = ax.imshow(
        data,
        aspect="auto",
        cmap=cmap,
        vmin=1e-9,
        vmax=vmax,
        interpolation="none",
    )

    cbar = fig.colorbar(
        im,
        ax=ax,
        location="bottom",
        shrink=0.35,
        pad=0.01,
    )
    cbar.set_label("feedContext distribution per account", fontsize=11)

    for y in h_lines:
        ax.axhline(y - 0.5, color="k", linewidth=1.2)
    for x in v_lines:
        ax.axvline(x - 0.5, color="k", linewidth=1.2)

    ax.set_xticks(range(n_cols))
    ax.set_xticklabels(matrix.columns)
    ax.set_yticks(range(n_rows))
    ax.set_yticklabels(matrix.index)

    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")
    ax.yaxis.tick_right()
    ax.yaxis.set_label_position("right")
    ax.set_xlabel("Account", fontsize=11)
    ax.set_ylabel("feedContext", fontsize=11)
    ax.tick_params(axis="x", labelsize=4.5, rotation=90)
    ax.tick_params(axis="y", labelsize=4.0, labelrotation=0)

    plt.tight_layout()
    fig.savefig(sys.stdout.buffer, format="png", dpi=300, bbox_inches="tight")


if __name__ == "__main__":
    main()
