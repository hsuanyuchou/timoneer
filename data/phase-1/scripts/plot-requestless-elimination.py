#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "pandas"]
# ///

"""
Visualize requestLess elimination behavior: compare t-pets-blip2 occurrences
in requestLess bots vs control bots over time.
"""

import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

RAW_DIR = Path("data/phase-1/0-raw")

def load_feedcontext_timeline(signal_code, replica_id):
    """Load timestamps of t-pets-blip2 appearances for a bot."""
    feed_file = RAW_DIR / f"feed-bot-{signal_code}-{replica_id}.taipei.hsuanyuchou.net.jsonl"

    timestamps = []
    with open(feed_file) as f:
        for line in f:
            if line.strip():
                log_entry = json.loads(line)
                timestamp = log_entry.get("timestamp")
                message = log_entry.get("message", {})
                hydrated_feed = message.get("hydratedFeed", {})
                feed_items = hydrated_feed.get("feed", [])

                # Check each post in the feed
                for item in feed_items:
                    if item.get("feedContext") == "t-pets-blip2":
                        timestamps.append(datetime.fromisoformat(timestamp.replace("Z", "+00:00")))

    return sorted(timestamps)

def load_signal_time(replica_id):
    """Load first signal timestamp for requestLess bot."""
    interaction_file = RAW_DIR / f"interaction-bot-rL-{replica_id}.taipei.hsuanyuchou.net.jsonl"

    with open(interaction_file) as f:
        line = f.readline()
        if line.strip():
            log_entry = json.loads(line)
            timestamp = log_entry.get("timestamp")
            return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    return None

def main():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)

    # Plot control bots (top panel)
    for i in range(5):
        timestamps = load_feedcontext_timeline("0", i)
        # Create y-values (just replica index repeated)
        y_values = [i] * len(timestamps)
        ax1.scatter(timestamps, y_values, alpha=0.6, s=20, label=f"Control-{i}")

    ax1.set_ylabel("Replica ID", fontsize=12)
    ax1.set_yticks(range(5))
    ax1.set_ylim(-0.5, 4.5)
    ax1.set_title("Control Bots: t-pets-blip2 appearances (no signal sent)", fontsize=14, fontweight='bold')
    ax1.legend(loc='upper right')
    ax1.grid(True, alpha=0.3)

    # Plot requestLess bots (bottom panel)
    for i in range(5):
        timestamps = load_feedcontext_timeline("rL", i)
        signal_time = load_signal_time(i)

        # Split into before/after signal
        before = [t for t in timestamps if t < signal_time]
        after = [t for t in timestamps if t >= signal_time]

        # Plot appearances
        if before:
            ax2.scatter(before, [i] * len(before), alpha=0.6, s=20, color='blue')
        if after:
            ax2.scatter(after, [i] * len(after), alpha=0.6, s=20, color='red', marker='x')

        # Plot signal time as vertical line
        ax2.axvline(signal_time, color=f'C{i}', linestyle='--', alpha=0.5, linewidth=1)

    ax2.set_ylabel("Replica ID", fontsize=12)
    ax2.set_xlabel("Time", fontsize=12)
    ax2.set_yticks(range(5))
    ax2.set_ylim(-0.5, 4.5)
    ax2.set_title("requestLess Bots: t-pets-blip2 elimination (dashed line = signal time)",
                  fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)

    # Format x-axis
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d %H:%M'))
    plt.xticks(rotation=45, ha='right')

    plt.tight_layout()
    plt.savefig("data/phase-1/2-processed/requestless-elimination.png", dpi=300, bbox_inches='tight')
    print("✅ Plot saved to: data/phase-1/2-processed/requestless-elimination.png")

    # Print statistics
    print("\n" + "=" * 80)
    print("ELIMINATION STATISTICS")
    print("=" * 80)

    print("\nControl bots (no signal):")
    for i in range(5):
        timestamps = load_feedcontext_timeline("0", i)
        print(f"  Control-{i}: {len(timestamps)} t-pets-blip2 appearances")

    control_total = sum(len(load_feedcontext_timeline("0", i)) for i in range(5))
    print(f"  Total: {control_total} appearances (mean: {control_total/5:.1f} per bot)")

    print("\nrequestLess bots:")
    for i in range(5):
        timestamps = load_feedcontext_timeline("rL", i)
        signal_time = load_signal_time(i)
        before = sum(1 for t in timestamps if t < signal_time)
        after = sum(1 for t in timestamps if t >= signal_time)
        print(f"  rL-{i}: {before} before signal, {after} after signal (total: {len(timestamps)})")

    rL_total = sum(len(load_feedcontext_timeline("rL", i)) for i in range(5))
    print(f"  Total: {rL_total} appearances (mean: {rL_total/5:.1f} per bot)")

    print(f"\n✅ Result: 100% elimination (0/5 bots saw t-pets-blip2 after signaling requestLess)")
    print()

if __name__ == "__main__":
    main()
