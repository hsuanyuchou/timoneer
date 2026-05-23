#!/usr/bin/env -S uv run --script
# /// script
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
#   "numpy>=1.24",
#   "seaborn>=0.12",
# ]
# ///
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"

SIGNAL_SHORT = ["rM", "iL", "iR", "iC", "iQ", "iX"]

COL_NAMES = [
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
]


def load_signal_data(
    files: list[Path],
    score_column: str,
    signal_label: str,
    epochs: list[int],
) -> pd.DataFrame:
    rows = []
    for path in files:
        df = pd.read_csv(path, sep="\t", header=None, names=COL_NAMES)
        df[score_column] = pd.to_numeric(df[score_column], errors="coerce")
        df = df[df["epoch"].isin(epochs)][["epoch", score_column]].dropna()
        df["signal"] = signal_label
        rows.append(df)
    if not rows:
        return pd.DataFrame(columns=["epoch", score_column, "signal"])
    return pd.concat(rows, ignore_index=True)


def plot(
    data: pd.DataFrame,
    score_column: str,
    signal_order: list[str],
    epochs: list[int],
    title: str,
):
    cb = sns.color_palette("colorblind")

    t_early, t_late = epochs[0], epochs[1]
    label_early = f"$T = {t_early}$"
    label_late = f"${t_late}$"

    data = data.copy()
    data["time"] = data["epoch"].map({t_early: label_early, t_late: label_late})
    data = data.dropna(subset=["time", score_column])

    fig, ax = plt.subplots(figsize=(6, 3))

    sns.violinplot(
        data=data,
        x="signal",
        y=score_column,
        hue="time",
        order=signal_order,
        hue_order=[label_early, label_late],
        split=True,
        inner="quart",
        cut=0,
        palette="dark:white",  # placeholder; we repaint below
        ax=ax,
    )

    # Repaint: ax.collections has one entry per half-violin, in order
    # [sig0-early, sig0-late, sig1-early, sig1-late, ...]
    collections = [c for c in ax.collections if hasattr(c, "get_paths")]
    for i, sig in enumerate(signal_order):
        color = cb[i]
        t0_idx, t144_idx = 2 * i, 2 * i + 1
        if t0_idx < len(collections):
            collections[t0_idx].set_facecolor((0, 0, 0, 0))  # fully transparent fill
            collections[t0_idx].set_edgecolor(color)
            collections[t0_idx].set_linewidth(1.5)
        if t144_idx < len(collections):
            r, g, b = color
            collections[t144_idx].set_facecolor((r, g, b, 1))
            collections[t144_idx].set_edgecolor(color)
            collections[t144_idx].set_linewidth(1.5)

    # Color inner quart lines: split violin produces 6 lines per group
    # indices 0-2: Q1/median/Q3 for early (outline) half → use signal color
    # indices 3-5: Q1/median/Q3 for late  (filled)  half → white for legibility
    lines = ax.lines
    for i in range(len(signal_order)):
        color = cb[i]
        for j in range(3):
            line_idx = i * 6 + j
            if line_idx < len(lines):
                lines[line_idx].set_color(color)
        for j in range(3, 6):
            line_idx = i * 6 + j
            if line_idx < len(lines):
                lines[line_idx].set_color("white")

    # Draw mean lines manually for each half-violin
    half_w = 0.5
    for i, sig in enumerate(signal_order):
        sub = data[data["signal"] == sig]
        color = cb[i]
        for epoch_label, x_start, x_end in [
            (label_early, i - half_w, i),
            (label_late, i, i + half_w),
        ]:
            vals = sub[sub["time"] == epoch_label][score_column].dropna()
            if vals.empty:
                continue
            ax.plot(
                [x_start, x_end],
                [vals.mean(), vals.mean()],
                color=color,
                linewidth=2,
                linestyle="-",
                zorder=10,
            )

    ax.set_xlabel("")
    ax.set_xticks(ax.get_xticks())
    ax.set_xticklabels(signal_order, fontsize=13)
    ax.set_ylabel("Alignment Score", fontsize=14)
    ax.set_ylim(0, 1)
    ax.yaxis.grid(True, alpha=0.3, linewidth=0.5)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=13)
    ax.tick_params(axis="y", labelsize=12)

    from matplotlib.legend_handler import HandlerBase
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, Rectangle

    class SplitPatchHandler(HandlerBase):
        def create_artists(
            self, legend, orig_handle, xd, yd, width, height, fontsize, trans
        ):
            left = Rectangle(
                (xd, yd),
                width / 2,
                height,
                facecolor=(0, 0, 0, 0),
                edgecolor="black",
                linewidth=1.5,
                transform=trans,
            )
            right = Rectangle(
                (xd + width / 2, yd),
                width / 2,
                height,
                facecolor="black",
                edgecolor="black",
                linewidth=1.5,
                transform=trans,
            )
            return [left, right]

    split_patch = Patch()
    mean_line = Line2D([0], [0], color="black", linewidth=2, linestyle="-")
    ax.legend(
        handles=[split_patch, mean_line],
        labels=[f"{label_early} vs. {label_late}", "Mean"],
        handler_map={split_patch: SplitPatchHandler()},
        fontsize=12,
        loc="upper right",
    )

    ax.set_title(title, fontsize=15)
    fig.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=150)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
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
        "--epochs",
        type=str,
        help="E.g. 0,9 or 0,18 or ...0,144",
    )
    parser.add_argument("--title", type=str, default="")

    # Parse signal+files pairs manually: --signal rM --files f1 f2 ... --signal iL --files ...
    # We need to handle repeated --signal / --files groups, so use a two-pass approach.
    args, remaining = parser.parse_known_args()

    epochs = [int(e.strip()) for e in args.epochs.split(",")]
    assert len(epochs) == 2, "--epochs must be exactly two values, e.g. 0,144"

    signal_file_groups: list[tuple[str, list[Path]]] = []
    i = 0
    while i < len(remaining):
        if remaining[i] == "--signal":
            sig = remaining[i + 1]
            i += 2
            files: list[Path] = []
            while i < len(remaining) and remaining[i] != "--signal":
                if remaining[i] == "--files":
                    i += 1
                else:
                    files.append(Path(remaining[i]))
                    i += 1
            signal_file_groups.append((sig, files))
        else:
            i += 1

    assert signal_file_groups, "provide at least one --signal NAME --files FILE..."

    signal_order = [sg[0] for sg in signal_file_groups]
    all_dfs = []
    for sig, files in signal_file_groups:
        df = load_signal_data(files, args.scorer, sig, epochs=epochs)
        print(
            f"  {sig}: loaded {len(df)} rows from {len(files)} files",
            file=sys.stderr,
        )
        all_dfs.append(df)

    combined = pd.concat(all_dfs, ignore_index=True)
    plot(combined, args.scorer, signal_order, epochs, args.title)
