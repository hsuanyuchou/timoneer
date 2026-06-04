#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pandas>=2.0",
#   "matplotlib>=3.7",
#   "seaborn>=0.12",
# ]
# ///
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from math import floor
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def parse_bot_id(filename: str) -> str:
    stem = Path(filename).stem
    if "." in stem:
        stem = stem.split(".")[0]
    return stem.replace("feed-", "")


def load_jsonl(
    input_path: Path,
    t0: datetime,
    tn: datetime,
    interval: timedelta,
) -> pd.DataFrame:
    rows = []
    last_t = t0
    with open(input_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            assert line
            data = json.loads(line)

            timestamp = data["timestamp"]
            t = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            if t < last_t or tn < t:
                continue
            epoch = floor((t - t0).total_seconds() / interval.total_seconds())

            feed = data["message"]["hydratedFeed"]["feed"]
            rows.append({"epoch": epoch, "feed_length": len(feed)})
            last_t = t
    return pd.DataFrame(rows, columns=["epoch", "feed_length"])


def load_data(
    input_files: list[Path],
    t0: datetime,
    tn: datetime,
    interval: timedelta,
) -> pd.DataFrame:
    all_data = []
    for input_path in input_files:
        bot_id = parse_bot_id(input_path.name)
        print(f"Loading {bot_id}...", file=sys.stderr)
        df = load_jsonl(input_path, t0, tn, interval)
        df["bot_id"] = bot_id
        all_data.append(df)
    feeds_df = pd.concat(all_data, ignore_index=True)
    print(
        f"Loaded {len(input_files)} files, {len(feeds_df)} total rows", file=sys.stderr
    )
    return feeds_df


def plot(
    df: pd.DataFrame,
    bot_ids: list[str],
    title: str,
    max_epoch: int = None,
):
    fig, ax = plt.subplots(figsize=(10, 3))
    palette = sns.color_palette("colorblind", n_colors=len(bot_ids))

    for bot_id, color in zip(bot_ids, palette):
        sub = df[df["bot_id"] == bot_id].sort_values("epoch")
        ax.scatter(
            sub["epoch"],
            sub["feed_length"],
            color=color,
            s=4,
            label=bot_id,
            zorder=10,
        )

    all_epochs = df["epoch"]
    ax.set_ylim(-1.5, 31.5)
    ax.set_xlim(0, max_epoch if max_epoch is not None else all_epochs.max())
    ax.grid(True, alpha=0.5, axis="y")
    ax.tick_params(axis="both", labelsize=11)
    ax.set_xlabel("Epoch", fontsize=11)
    ax.set_ylabel("Feed Length", fontsize=11)
    if title != "":
        ax.set_title(title, fontsize=14, pad=20)
    if len(bot_ids) > 1:
        ax.legend(
            loc="lower center",
            bbox_to_anchor=(0.5, 0.95),
            ncol=len(bot_ids),
            fontsize=11,
            markerscale=3,
            handletextpad=0,
            frameon=False,
        )

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "input_files",
        nargs="+",
        type=Path,
        help="0-raw/feed-*.jsonl",
    )
    parser.add_argument("--max-epoch", type=int, default=None)
    parser.add_argument("--title", type=str, default="")
    parser.add_argument("--t0", type=str, default="2026-05-25T08:39:00+00:00")
    parser.add_argument("--tn", type=str, default="2026-06-01T08:49:00+00:00")
    parser.add_argument(
        "--interval", type=int, default=10, help="Epoch interval in minutes"
    )
    args = parser.parse_args()
    assert 1 <= len(args.input_files) <= 10

    t0 = datetime.fromisoformat(args.t0)
    tn = datetime.fromisoformat(args.tn)
    interval = timedelta(minutes=args.interval)

    df = load_data(args.input_files, t0, tn, interval)

    if args.max_epoch is not None:
        df = df[df["epoch"] <= args.max_epoch]

    bot_ids = [parse_bot_id(f.name) for f in args.input_files]
    plot(df, bot_ids=bot_ids, title=args.title, max_epoch=args.max_epoch)
