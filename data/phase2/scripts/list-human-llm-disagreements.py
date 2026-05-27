#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
List AT URIs ranked by max |human - model_i| across all scored (uri, preference) pairs.
"""
import argparse
import json
import sys


def load_human_scores(filepath: str) -> dict[tuple[str, str], float]:
    scores = {}
    with open(filepath) as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("block", 0) > 9:
                continue
            if r.get("score", -1) < 0:
                continue
            scores[(r["uri"], r["preference"])] = r["score"]
    return scores


def load_llm_scores(filepath: str, preference: str) -> dict[tuple[str, str], float]:
    scores = {}
    with open(filepath) as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            msg = r.get("message", {})
            uri = msg.get("uri")
            score = msg.get("alignmentScore")
            if uri and score is not None:
                scores[(uri, preference)] = score
    return scores


def main():
    parser = argparse.ArgumentParser(
        description="Rank URIs by max |human - LLM| disagreement"
    )
    parser.add_argument("human_scores", help="Human annotation JSONL file")
    parser.add_argument(
        "--haiku-dir", required=True, help="Directory containing scores-{pref}-haiku.jsonl"
    )
    parser.add_argument(
        "--opus-dir", required=True, help="Directory containing scores-{pref}-opus.jsonl"
    )
    parser.add_argument(
        "--gemma-dir", required=True, help="Directory containing scores-{pref}-gemma.jsonl"
    )
    parser.add_argument(
        "--top", type=int, default=None, help="Show only top N URIs (default: all)"
    )
    sort_group = parser.add_mutually_exclusive_group()
    sort_group.add_argument("--max-diff", dest="sort", action="store_const", const="max",
                            default="max", help="Sort by max |human - model| (default)")
    sort_group.add_argument("--mean-diff", dest="sort", action="store_const", const="mean",
                            help="Sort by mean |human - model|")
    args = parser.parse_args()

    human = load_human_scores(args.human_scores)

    llm_scores: dict[tuple[str, str], list[float]] = {}
    for pref in ("8", "a", "f"):
        for model, dir_ in (("haiku", args.haiku_dir), ("opus", args.opus_dir), ("gemma", args.gemma_dir)):
            path = f"{dir_}/scores-{pref}-{model}.jsonl"
            try:
                scores = load_llm_scores(path, pref)
            except FileNotFoundError:
                print(f"Warning: {path} not found, skipping", file=sys.stderr)
                continue
            for key, score in scores.items():
                llm_scores.setdefault(key, []).append(score)

    rows = []
    for (uri, pref), human_score in human.items():
        llm_vals = llm_scores.get((uri, pref), [])
        if not llm_vals:
            continue
        diffs = [abs(human_score - v) for v in llm_vals]
        max_diff = max(diffs)
        mean_diff = sum(diffs) / len(diffs)
        rows.append((uri, pref, human_score, llm_vals, max_diff, mean_diff))

    sort_key = 4 if args.sort == "max" else 5
    rows.sort(key=lambda r: r[sort_key], reverse=True)

    if args.top is not None:
        rows = rows[:args.top]

    pref_label = {"8": "P8", "a": "P10", "f": "P15"}
    print(f"{'max_diff':>8}  {'mean_diff':>9}  {'human':>6}  {'llm_vals':>30}  {'pref':>4}  uri")
    for uri, pref, human_score, llm_vals, max_diff, mean_diff in rows:
        llm_str = " ".join(f"{v:.2f}" for v in llm_vals)
        print(f"{max_diff:8.3f}  {mean_diff:9.3f}  {human_score:6.2f}  {llm_str:>30}  {pref_label[pref]:>4}  {uri}")


if __name__ == "__main__":
    main()
