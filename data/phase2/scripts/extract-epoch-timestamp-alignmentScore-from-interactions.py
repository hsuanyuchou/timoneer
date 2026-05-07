#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone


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
        description="Extract (epoch, timestamp, alignmentScore) from interaction*.jsonl"
    )
    parser.add_argument("file_path")
    parser.add_argument("--t0", dest="start_time")
    parser.add_argument("--tn", dest="end_time")
    parser.add_argument(
        "--no-epoch",
        dest="no_epoch",
        action="store_true",
        help="Skip epoch calculation and print -1 instead",
    )

    args = parser.parse_args()
    assert args.no_epoch != bool(args.start_time and args.end_time)

    if args.no_epoch:
        t0 = datetime.min.replace(tzinfo=timezone.utc)
        tn = datetime.max.replace(tzinfo=timezone.utc)
        epoch = -1
    else:
        t0 = datetime.fromisoformat(args.start_time.replace("Z", "+00:00"))
        tn = datetime.fromisoformat(args.end_time.replace("Z", "+00:00"))
        epoch = 0

    IDEAL_INTERVAL = timedelta(minutes=10)
    last_t = t0
    for data in read_jsonl_lines(args.file_path):
        assert "timestamp" in data
        timestamp = data.get("timestamp")
        t = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

        assert t >= t0
        assert t >= last_t
        if t > tn:
            break

        if not args.no_epoch:
            interval = t - last_t
            epoch += round(interval.total_seconds() / IDEAL_INTERVAL.total_seconds())

        assert "message" in data
        if "error" in data["message"]:
            alignment_score = ""
        else:
            assert "alignmentScore" in data["message"], data["message"]
            alignment_score = data["message"]["alignmentScore"]

        print(epoch, timestamp, alignment_score, sep="\t")

        last_t = t
