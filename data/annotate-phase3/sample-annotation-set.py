#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

"""Draws the Phase 3 human-annotation sample:
25 in-group + 25 out-group posts per preference,
written as a (uri, preference, group) TSV.

Reads `data/phase3/0-raw/feeds-bot3-*.jsonl` directly (hardcoded path).

Time window:
a single line (1-indexed) of each feeds file,
defaulting to line 73 = epoch 72 (2026-07-06T08:55Z, Day 3 of the run).
Human-LLM scoring agreement is a per-post judgment call
and is not expected to depend on whether the feed has reached steady state
(see ANNOTATION_DESIGN.md),
so a single fixed epoch is sufficient.
Pass --line to sample a different epoch if needed.
All feeds files in this run have exactly 153 lines
(one per hourly cron tick, 2026-07-03 through 2026-07-09),
so a fixed line number is safe here
and does not need per-account epoch-count handling.

Post pool:
all posts appearing in that feed snapshot,
deduplicated by URI.
Sampling from the full feed instead of `interactions-*.jsonl` avoids
validating only the model's own extreme picks
and covers the score range it actually assigns
across all ~30 posts per snapshot.

Sampling design (see ANNOTATION_DESIGN.md):
- For each of the 12 preferences,
  "in-group" = posts that appeared in a feed
  belonging to an account running under that preference (any arm/replica).
  "out-group" = posts that appeared in a feed
  belonging to a different preference
  or the shared control/random-rM accounts, in the same window.
- 25 in + 25 out per preference, seeded for reproducibility.
"""

import argparse
import csv
import json
import random
import re
import sys
from pathlib import Path

SEED = 9789869866262
RAW_DIR = Path(__file__).resolve().parent.parent / "phase3" / "0-raw"
FEEDS_GLOB = "feeds-bot3-*.jsonl"
DEFAULT_LINE = 73  # 1-indexed; line 73 = epoch 72

PREFERENCES = [
    "E0",
    "E8",
    "Ea",
    "Ef",
    "P0b",
    "P0e",
    "P1b",
    "P1e",
    "P2b",
    "P2e",
    "P3b",
    "P3e",
]
N_IN = 25
N_OUT = 25

# feeds-bot3-{preference}-{arm}-{replica}.{hostname}.jsonl
# Control/random-baseline accounts are named feeds-bot3-0-0-* / feeds-bot3-0-rM-*
# and carry no preference; their posts are eligible as out-group only.
FILENAME_RE = re.compile(r"^feeds-bot3-([^.]+?)-\d+\..*\.jsonl$")


def preference_for_filename(name):
    m = FILENAME_RE.match(name)
    if not m:
        return None
    stem = m.group(1)  # e.g. "E8-rM" or "0-0" or "0-rM"
    pref = stem.rsplit("-", 1)[0]
    return pref if pref in PREFERENCES else None


def uris_at_line(path, line):
    with path.open() as fh:
        lines = fh.readlines()
    if line - 1 >= len(lines):
        return set()
    entry = json.loads(lines[line - 1])
    feed = entry["message"]["hydratedFeed"]["feed"]
    return {item["post"]["uri"] for item in feed}


def load_phase3_posts(line):
    """Returns {preference: {"in": [uri, ...], "out": [uri, ...]}}."""
    by_pref = {pref: set() for pref in PREFERENCES}
    all_uris = set()

    for path in sorted(RAW_DIR.glob(FEEDS_GLOB)):
        pref = preference_for_filename(path.name)
        uris = uris_at_line(path, line)
        all_uris |= uris
        if pref is not None:
            by_pref[pref] |= uris

    return {
        pref: {
            "in": sorted(by_pref[pref]),
            "out": sorted(all_uris - by_pref[pref]),
        }
        for pref in PREFERENCES
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--line",
        type=int,
        default=DEFAULT_LINE,
        help=f"1-indexed line number (epoch) to sample from (default: {DEFAULT_LINE})",
    )
    args = parser.parse_args()

    rng = random.Random(SEED)
    posts_by_pref = load_phase3_posts(args.line)

    rows = []
    for pref in PREFERENCES:
        pool = posts_by_pref[pref]
        if len(pool["in"]) < N_IN or len(pool["out"]) < N_OUT:
            print(
                f"warning: {pref} has only {len(pool['in'])} in-group / "
                f"{len(pool['out'])} out-group candidates (need {N_IN}/{N_OUT})",
                file=sys.stderr,
            )
        in_sample = rng.sample(pool["in"], min(N_IN, len(pool["in"])))
        out_sample = rng.sample(pool["out"], min(N_OUT, len(pool["out"])))
        rows += [(uri, pref, "in") for uri in in_sample]
        rows += [(uri, pref, "out") for uri in out_sample]

    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(["uri", "preference", "group"])
    writer.writerows(rows)


if __name__ == "__main__":
    main()
