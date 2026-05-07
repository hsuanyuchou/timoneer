#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

import argparse
import json
import sys
from datetime import datetime
from math import floor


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
    parser.add_argument("--t0", dest="start_time", required=True)
    parser.add_argument("--tn", dest="end_time", required=True)

    args = parser.parse_args()
    t0 = datetime.fromisoformat(args.start_time.replace("Z", "+00:00"))
    tn = datetime.fromisoformat(args.end_time.replace("Z", "+00:00"))

    last_epoch = -1
    for data in read_jsonl_lines(args.file_path):
        assert "timestamp" in data
        timestamp = data.get("timestamp")
        t = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

        if t < t0 or tn < t:
            continue

        minutes_from_start = (t - t0).total_seconds() / 60
        epoch = int(floor(minutes_from_start / 10.0))
        assert epoch > last_epoch, timestamp
        last_epoch = epoch

        assert "message" in data
        assert "alignmentScore" in data["message"], data["message"]
        alignment_score = data["message"]["alignmentScore"]

        print(epoch, timestamp, alignment_score, sep="\t")
