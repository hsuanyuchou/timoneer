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

_PREF_COND_ORDER = [
    ("0", ["iS0", "iSrM"]),
    ("8", ["00rM", "iSrM", "iSrM3", "iSrM5", "iSrMN", "iSrMrL"]),
    ("a", ["00rM", "iSrM", "iSrM3", "iSrM5", "iSrMN", "iSrMrL"]),
    ("f", ["00rM", "iSrM", "iSrM3", "iSrM5", "iSrMN", "iSrMrL"]),
]

_REPLICA_ORDER: dict[tuple[str, str], list[int]] = {
    ("0", "iS0"): [3, 0, 2, 4, 1],
    ("0", "iSrM"): [0, 3, 2, 1, 4],
    ("8", "00rM"): [2, 4, 3, 0, 1],
    ("8", "iSrM"): [3, 4, 0, 1, 2],
    ("8", "iSrM3"): [0, 2, 4, 3, 1],
    ("8", "iSrM5"): [0, 1, 4, 2, 3],
    ("8", "iSrMN"): [3, 4, 2, 0, 1],
    ("8", "iSrMrL"): [0, 3, 4, 1, 2],
    ("a", "00rM"): [0, 4, 1, 2, 3],
    ("a", "iSrM"): [0, 1, 3, 2, 4],
    ("a", "iSrM3"): [2, 0, 3, 1, 4],
    ("a", "iSrM5"): [0, 1, 2, 3, 4],
    ("a", "iSrMN"): [2, 1, 0, 3, 4],
    ("a", "iSrMrL"): [2, 4, 0, 3, 1],
    ("f", "00rM"): [1, 3, 2, 4, 0],
    ("f", "iSrM"): [0, 2, 4, 1, 3],
    ("f", "iSrM3"): [1, 0, 2, 3, 4],
    ("f", "iSrM5"): [1, 0, 2, 3, 4],
    ("f", "iSrMN"): [1, 3, 0, 2, 4],
    ("f", "iSrMrL"): [4, 1, 2, 3, 0],
}

ACCOUNT_ORDER = [
    (pref, cond, replica)
    for pref, conds in _PREF_COND_ORDER
    for cond in conds
    for replica in _REPLICA_ORDER.get((pref, cond), range(5))
]

_T_PREFIX_ORDER = [
    (1, "t-news"),
    (2, "t-photography"),
    (3, "t-sports"),
    (4, "t-books"),
    (5, "t-nature"),
    (6, "t-art"),
    (7, "t-pets"),
    #
    (81, "t-politics"),
    (82, "t-science"),
    (83, "t-tech"),
    #
    (101, "t-music"),
    (102, "t-fitness"),
    #
    (151, "t-gaming"),
    (152, "t-dev"),
    (153, "t-fanart"),
    (154, "t-furry"),
]


def categorize_fc(fc: str) -> tuple:
    if fc.startswith("nettop"):
        return (0, 0, fc)
    if fc.startswith("userAff"):
        return (1, 0, fc)
    if fc.startswith("t-"):
        for rank, prefix in _T_PREFIX_ORDER:
            if fc.startswith(prefix):
                return (2, rank, fc)
        return (2, 999, fc)
    if fc.startswith("ner:"):
        return (3, 0, fc)
    if fc.startswith("ub:"):
        return (4, 0, fc)
    if fc.startswith("clusterv3:"):
        return (5, int(fc.split(":")[1]), fc)
    return (-1, 0, fc)


def category_of(fc: str) -> str:
    if fc.startswith("clusterv3:"):
        return "clusterv3"
    if fc.startswith("ner:"):
        return "ner"
    if fc.startswith("nettop"):
        return "nettop"
    if fc.startswith("t-"):
        return "t-*-blip2*"
    if fc.startswith("ub:"):
        return "ub"
    if fc.startswith("userAff"):
        return "userAff"
    return "other"


def account_label(path: Path) -> str:
    name = path.stem.split("_", 1)[1]
    if name == "public":
        return "public"
    parts = name.split("-")  # bot, pref, cond, replica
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

    # Sort account columns: public first, then by CONDITION_ORDER
    col_order = []
    if "public" in matrix.columns:
        col_order.append("public")
    for pref, cond, replica in ACCOUNT_ORDER:
        label = f"{pref}-{cond}-{replica}"
        if label in matrix.columns:
            col_order.append(label)
    for c in matrix.columns:
        if c not in col_order:
            col_order.append(c)
    matrix = matrix[col_order]

    print(f"Matrix shape: {matrix.shape}  (feedContexts × accounts)", file=sys.stderr)

    # Compute horizontal separator positions.
    # Dark lines: between feedContext categories.
    # Light lines: between different topics within the t-*-blip2* block.
    fc_list = list(matrix.index)
    categories = [category_of(fc) for fc in fc_list]
    h_lines_dark = [
        i for i in range(1, len(categories)) if categories[i] != categories[i - 1]
    ]
    h_lines_light = [
        i
        for i in range(1, len(fc_list))
        if (fc_list[i].startswith("t-") and fc_list[i - 1].startswith("t-"))
        and fc_list[i].split("-")[1] != fc_list[i - 1].split("-")[1]
    ]

    # Compute vertical separator positions.
    # Dark lines: pref-group boundaries (public → bots, and between prefs).
    # Light lines: condition boundaries within a pref group (every 5 columns).
    v_lines_dark, v_lines_light = [], []
    if "public" in col_order:
        v_lines_dark.append(1)
    prev_pref = None
    for i, col in enumerate(col_order):
        if col == "public":
            continue
        pref = col.split("-")[0]
        if prev_pref is not None and pref != prev_pref:
            v_lines_dark.append(i)
        prev_pref = pref
    for i in range(6, len(col_order), 5):
        if i not in v_lines_dark:
            v_lines_light.append(i)

    n_rows, n_cols = matrix.shape
    cell_size = 0.07  # inches per cell — equal for both axes → square cells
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

    for y in h_lines_light:
        ax.axhline(y - 0.5, color="0.7", linewidth=0.7)
    for x in v_lines_light:
        ax.axvline(x - 0.5, color="0.7", linewidth=0.7)
    for y in h_lines_dark:
        ax.axhline(y - 0.5, color="k", linewidth=0.7)
    for x in v_lines_dark:
        ax.axvline(x - 0.5, color="k", linewidth=0.7)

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
