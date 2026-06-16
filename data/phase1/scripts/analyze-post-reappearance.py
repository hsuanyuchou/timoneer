#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
import argparse
import json
import sys
from datetime import datetime
from typing import Dict, List, Tuple


def load_interactions(interaction_file: str) -> List[Dict]:
    interactions = []
    with open(interaction_file, "r") as f:
        for line in f:
            if line.strip():
                data = json.loads(line)
                msg = data["message"]
                interactions.append(
                    {
                        "uri": msg["item"],
                        "timestamp": datetime.fromisoformat(
                            data["timestamp"].replace("Z", "+00:00")
                        ),
                    }
                )
    return sorted(interactions, key=lambda x: x["timestamp"])


def load_feeds(feed_file: str) -> List[Dict]:
    feeds = []
    with open(feed_file, "r") as f:
        for line in f:
            if line.strip():
                data = json.loads(line)
                msg = data["message"]
                post_uris = set()
                if "hydratedFeed" in msg and "feed" in msg["hydratedFeed"]:
                    for item in msg["hydratedFeed"]["feed"]:
                        if "post" in item and "uri" in item["post"]:
                            post_uris.add(item["post"]["uri"])
                feeds.append(
                    {
                        "timestamp": datetime.fromisoformat(
                            data["timestamp"].replace("Z", "+00:00")
                        ),
                        "post_uris": post_uris,
                    }
                )
    return sorted(feeds, key=lambda x: x["timestamp"])


def count_reappearances(interactions: List[Dict], feeds: List[Dict]) -> Tuple[int, int]:
    uri_to_first_interaction_time: Dict[str, datetime] = {}
    for interaction in interactions:
        uri = interaction["uri"]
        t = interaction["timestamp"]
        if (
            uri not in uri_to_first_interaction_time
            or t < uri_to_first_interaction_time[uri]
        ):
            uri_to_first_interaction_time[uri] = t

    reappeared = 0
    disappeared = 0

    for uri, t0 in uri_to_first_interaction_time.items():
        if any(uri in feed["post_uris"] for feed in feeds if feed["timestamp"] > t0):
            reappeared += 1
        else:
            disappeared += 1

    unique_uri_count = len(uri_to_first_interaction_time)
    assert reappeared + disappeared == unique_uri_count
    return unique_uri_count, reappeared


def main():
    parser = argparse.ArgumentParser(
        description="For each unique interacted post URI, check whether it reappears after first interaction."
    )
    parser.add_argument("feed_file", help="E.g., clipped-feeds-bot-rL-0.jsonl")
    parser.add_argument(
        "interaction_file", help="E.g., clipped-interactions-bot-rL-0.jsonl"
    )
    args = parser.parse_args()

    print(f"Loading {args.interaction_file}...", file=sys.stderr)
    interactions = load_interactions(args.interaction_file)

    print(f"Loading {args.feed_file}...", file=sys.stderr)
    feeds = load_feeds(args.feed_file)

    print("Counting reappearances of interacted posts...", file=sys.stderr)
    unique_uri_count, reappeared = count_reappearances(interactions, feeds)

    reappear_ratio = reappeared / unique_uri_count
    print(f"unique_uris\treappeared\treappear_ratio")
    print(f"{unique_uri_count}\t{reappeared}\t{reappear_ratio:.4f}")


if __name__ == "__main__":
    main()
