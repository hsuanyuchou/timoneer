#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

import json
import sys


def extract_feed_data(file_path):
    """
    Reads a JSONL file and prints (.timestamp, postUri, feedContext)
    tuples for each object in the .message.data.feed array.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line_number, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue

                try:
                    data = json.loads(line)

                    assert "timestamp" in data
                    timestamp = data.get("timestamp")

                    assert "message" in data
                    if "data" in data["message"]:
                        feed_list = (
                            data.get("message", {}).get("data", {}).get("feed", [])
                        )
                    elif "hydratedFeed" in data["message"]:
                        feed_list = (
                            data.get("message", {})
                            .get("hydratedFeed", {})
                            .get("feed", [])
                        )

                    if isinstance(feed_list, list):
                        for item in feed_list:
                            post_uri = item.get("post", {}).get("uri")
                            feed_context = item.get("feedContext")

                            # print((timestamp, post_uri, feed_context))
                            print(timestamp, post_uri, feed_context, sep="\t")

                except json.JSONDecodeError:
                    print(
                        f"Skipping invalid JSON on line {line_number}", file=sys.stderr
                    )
                except Exception as e:
                    print(f"Error on line {line_number}: {e}", file=sys.stderr)

    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python script_name.py ./path/to/feed-account.nickname.jsonl")
        sys.exit(1)

    extract_feed_data(sys.argv[1])
