#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

EPOCH_0_START = "2026-04-27T06:48Z"
EPOCH_0_END = "2026-04-27T06:53Z"
EPOCH_144_START = "2026-04-28T06:48Z"
EPOCH_144_END = "2026-04-28T06:53Z"


def parse_timestamp(ts_str):
    return datetime.fromisoformat(ts_str.replace("Z", "+00:00"))


def is_in_target_window(timestamp):
    t = parse_timestamp(timestamp)
    t0_start = parse_timestamp(EPOCH_0_START)
    t0_end = parse_timestamp(EPOCH_0_END)
    t144_start = parse_timestamp(EPOCH_144_START)
    t144_end = parse_timestamp(EPOCH_144_END)

    return (t0_start <= t <= t0_end) or (t144_start <= t <= t144_end)


def read_jsonl_lines(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def main(feed_files):
    seen_uris = set()
    for feed_path in feed_files:
        for data in read_jsonl_lines(feed_path):
            timestamp = data["timestamp"]

            if not is_in_target_window(timestamp):
                continue

            feed_list = data["message"]["hydratedFeed"]["feed"]
            for item in feed_list:
                post = item["post"]
                uri = post["uri"]

                if uri in seen_uris:
                    continue
                seen_uris.add(uri)

                print(f"{uri}\t{json.dumps(post)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract posts from feeds at specific epochs"
    )
    parser.add_argument("files", nargs="+")
    parser.add_argument("--epoch", required=True)
    args = parser.parse_args()

    epochs = sorted([int(e.strip()) for e in args.epoch.split(",")])
    assert epochs == [0, 144], f"Expected epochs [0, 144], got {epochs}"

    feed_files = sorted([Path(f) for f in args.files])
    main(feed_files)
