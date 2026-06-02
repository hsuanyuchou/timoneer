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
from math import floor


def read_jsonl_lines(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            yield data


def extract_fields(message: dict) -> tuple:
    empty = ("", "", "", "", "")
    if "error" in message:
        return empty
    interactions = message.get("interactions", [])
    for interaction in interactions:
        if "requestMore" in interaction.get("event", ""):
            score = interaction.get("alignmentScore")
            return (
                "" if score is None else score,
                interaction.get("reqId", ""),
                interaction.get("feedContext", ""),
                interaction.get("item", ""),
                (
                    ""
                    if interaction.get("postIndex") is None
                    else interaction.get("postIndex")
                ),
            )
    return empty


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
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

    # Phase 2.1 interval is 10 minutes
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
            epoch = floor((t - t0).total_seconds() / IDEAL_INTERVAL.total_seconds())

        assert "message" in data
        alignment_score, req_id, feed_context, uri, post_index = extract_fields(
            data["message"]
        )

        print(
            epoch,
            timestamp,
            alignment_score,
            req_id,
            feed_context,
            uri,
            post_index,
            sep="\t",
        )

        last_t = t
