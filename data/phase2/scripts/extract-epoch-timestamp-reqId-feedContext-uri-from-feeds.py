#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

import argparse
import json
import sys
from datetime import datetime, timedelta


def read_jsonl_lines(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            data = json.loads(line)
            yield data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract (epoch, timestamp, reqId, feedContext, uri) from feed*.jsonl"
    )
    parser.add_argument("file_path")
    parser.add_argument("--t0", dest="start_time", required=True)
    parser.add_argument("--tn", dest="end_time", required=True)

    args = parser.parse_args()
    t0 = datetime.fromisoformat(args.start_time.replace("Z", "+00:00"))
    tn = datetime.fromisoformat(args.end_time.replace("Z", "+00:00"))

    IDEAL_INTERVAL = timedelta(minutes=10)
    last_t = t0
    epoch = 0
    for data in read_jsonl_lines(args.file_path):
        timestamp = data["timestamp"]
        t = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

        assert t >= t0
        assert t >= last_t
        if t > tn:
            break
        interval = t - last_t
        epoch += round(interval.total_seconds() / IDEAL_INTERVAL.total_seconds())

        for post in data["message"]["hydratedFeed"]["feed"]:
            reqId = post["reqId"] if "public" not in args.file_path else ""
            feed_context = post["feedContext"]
            uri = post["post"]["uri"]
            print(epoch, timestamp, reqId, feed_context, uri, sep="\t")

        last_t = t
