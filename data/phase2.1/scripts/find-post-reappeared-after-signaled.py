#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas"]
# ///
import argparse
from pathlib import Path

import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--feeds-tsv", type=Path, required=True)
parser.add_argument("--interactions-tsv", type=Path, required=True)
args = parser.parse_args()

assert args.feeds_tsv.exists()
assert args.interactions_tsv.exists()

# interaction TSV: epoch, timestamp, score, reqId, feedContext, uri, post_index
interactions = pd.read_csv(
    args.interactions_tsv,
    sep="\t",
    header=None,
    usecols=[1, 5],
    names=["signal_time", "uri"],
)
interactions["signal_time"] = pd.to_datetime(interactions["signal_time"])

# feed TSV: epoch, timestamp, reqId, feedContext, uri
feeds = pd.read_csv(
    args.feeds_tsv,
    sep="\t",
    header=None,
    usecols=[1, 4],
    names=["feed_time", "uri"],
)
feeds["feed_time"] = pd.to_datetime(feeds["feed_time"])

# URIs signaled more than once: second signal proves reappearance.
uri_signal_counts = interactions["uri"].value_counts()
multi_uris = set(uri_signal_counts[uri_signal_counts > 1].index)
if multi_uris:
    print(next(iter(multi_uris)))
    return

# URIs signaled exactly once: check via merge with feeds.
merged = pd.merge(interactions, feeds, on="uri")
reappeared = merged.loc[merged["feed_time"] > merged["signal_time"], "uri"]
if not reappeared.empty:
    print(reappeared.iloc[0])
    return

print("None")
