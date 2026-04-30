#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas"]
# ///

"""
Analyze requestLess signal behavior: check if t-pets-blip2 feedContext
is eliminated from feeds after signaling requestLess to posts with that context.
"""

import json
from pathlib import Path
from collections import defaultdict

# Paths
RAW_DIR = Path("data/phase-1/0-raw")
INTERACTION_DIR = RAW_DIR
FEED_DIR = RAW_DIR

# Find all requestLess bot files (rL-0 through rL-4)
def analyze_replica(replica_id: int):
    feed_file = FEED_DIR / f"feed-bot-rL-{replica_id}.taipei.hsuanyuchou.net.jsonl"
    interaction_file = INTERACTION_DIR / f"interaction-bot-rL-{replica_id}.taipei.hsuanyuchou.net.jsonl"

    if not feed_file.exists():
        print(f"❌ Missing feed file: {feed_file}")
        return None
    if not interaction_file.exists():
        print(f"❌ Missing interaction file: {interaction_file}")
        return None

    # Load interactions to find first requestLess signal timestamp
    first_signal_time = None
    target_feedcontext = None
    with open(interaction_file) as f:
        for line in f:
            if line.strip():
                log_entry = json.loads(line)
                if first_signal_time is None:
                    first_signal_time = log_entry.get("timestamp")
                    message = log_entry.get("message", {})
                    target_feedcontext = message.get("feedContext")
                    break

    if not first_signal_time or not target_feedcontext:
        print(f"⚠️  rL-{replica_id}: No interaction found")
        return None

    # Count t-pets-blip2 occurrences before and after first signal
    counts_before = 0
    counts_after = 0
    feeds_before = 0
    feeds_after = 0

    last_timestamp = None

    with open(feed_file) as f:
        for line in f:
            if line.strip():
                log_entry = json.loads(line)
                timestamp = log_entry.get("timestamp")
                message = log_entry.get("message", {})
                feedcontext = message.get("feedContext")

                if timestamp < first_signal_time:
                    if last_timestamp != timestamp:
                        feeds_before += 1
                        last_timestamp = timestamp
                    if feedcontext == target_feedcontext:
                        counts_before += 1
                else:
                    if last_timestamp != timestamp:
                        feeds_after += 1
                        last_timestamp = timestamp
                    if feedcontext == target_feedcontext:
                        counts_after += 1

    result = {
        "replica": replica_id,
        "first_signal": first_signal_time,
        "target_context": target_feedcontext,
        "feeds_before": feeds_before,
        "feeds_after": feeds_after,
        "t_pets_before": counts_before,
        "t_pets_after": counts_after,
        "eliminated": counts_after == 0
    }

    return result

def main():
    print("=" * 80)
    print("Analyzing requestLess (rL) signal: t-pets-blip2 elimination")
    print("=" * 80)
    print()

    results = []
    for i in range(5):
        result = analyze_replica(i)
        if result:
            results.append(result)

    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()

    for r in results:
        status = "✅ ELIMINATED" if r["eliminated"] else "❌ NOT ELIMINATED"
        print(f"rL-{r['replica']}: {status}")
        print(f"  First signal: {r['first_signal']}")
        print(f"  Target context: {r['target_context']}")
        print(f"  Feeds before signal: {r['feeds_before']}")
        print(f"  Feeds after signal: {r['feeds_after']}")
        print(f"  {r['target_context']} before: {r['t_pets_before']} posts")
        print(f"  {r['target_context']} after: {r['t_pets_after']} posts")
        print()

    eliminated_count = sum(1 for r in results if r["eliminated"])
    print(f"Result: {eliminated_count}/{len(results)} replicas show complete elimination")
    print()

if __name__ == "__main__":
    main()
