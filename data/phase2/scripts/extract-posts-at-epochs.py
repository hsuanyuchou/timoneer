#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

EPOCH_0_START = "2026-04-27T06:48Z"
EPOCH_INTERVAL_MINUTES = 10
WINDOW_DURATION_MINUTES = 5


def parse_timestamp(ts_str):
    return datetime.fromisoformat(ts_str.replace("Z", "+00:00"))


def calculate_epoch_window(epoch_num):
    base = parse_timestamp(EPOCH_0_START)
    epoch_start = base + timedelta(minutes=epoch_num * EPOCH_INTERVAL_MINUTES)
    epoch_end = epoch_start + timedelta(minutes=WINDOW_DURATION_MINUTES)
    return epoch_start, epoch_end


def is_in_target_window(timestamp, target_epochs):
    t = parse_timestamp(timestamp)

    for epoch_num in target_epochs:
        epoch_start, epoch_end = calculate_epoch_window(epoch_num)
        if epoch_start <= t <= epoch_end:
            return True

    return False


def read_jsonl_lines(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def main(feed_files, target_epochs):
    seen_uris = set()
    for feed_path in feed_files:
        for data in read_jsonl_lines(feed_path):
            timestamp = data["timestamp"]

            if not is_in_target_window(timestamp, target_epochs):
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
    parser.add_argument("files", nargs="+", help="Feed JSONL files to process")
    parser.add_argument(
        "--epoch",
        required=True,
        help="E.g., '0,9,18,36,72,144'",
    )
    args = parser.parse_args()

    epochs = sorted([int(e.strip()) for e in args.epoch.split(",")])

    for epoch_num in epochs:
        start, end = calculate_epoch_window(epoch_num)

    feed_files = sorted([Path(f) for f in args.files])
    main(feed_files, epochs)
