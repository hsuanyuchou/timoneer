#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "matplotlib",
#   "scipy",
# ]
# ///
import argparse
import json
import sys
from typing import Dict

import matplotlib
import matplotlib.pyplot as plt
from scipy.stats import kendalltau

matplotlib.use("Agg")


def load_scores(filepath: str) -> Dict[str, float]:
    scores = {}
    with open(filepath, "r") as f:
        for line in f:
            if not line.strip():
                continue
            record = json.loads(line)
            message = record.get("message", {})
            uri = message.get("uri")
            score = message.get("alignmentScore")
            if uri and score is not None:
                scores[uri] = score
    return scores


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scores_a", help="First JSONL scores file")
    parser.add_argument("scores_b", help="Second JSONL scores file")
    parser.add_argument(
        "--model-a",
        required=True,
        help="Name of model A (e.g., Haiku)",
    )
    parser.add_argument(
        "--model-b",
        required=True,
        help="Name of model B (e.g., Opus)",
    )
    parser.add_argument(
        "--preference",
        required=True,
        help="Preference label (e.g., P8)",
    )
    args = parser.parse_args()

    scores_a = load_scores(args.scores_a)
    scores_b = load_scores(args.scores_b)

    common_uris = set(scores_a.keys()) & set(scores_b.keys())

    assert common_uris

    x = [scores_a[uri] for uri in common_uris]
    y = [scores_b[uri] for uri in common_uris]

    tau, p_value = kendalltau(x, y)
    print(
        f"{args.model_a} vs {args.model_b} ({args.preference}): tau={tau:.3f}, p={p_value:.2e}, n={len(common_uris)}",
        file=sys.stderr,
    )

    fig, ax = plt.subplots(figsize=(8, 8))
    ax.scatter(x, y, alpha=0.5, s=10)

    ax.plot([0, 1], [0, 1], "r--", alpha=0.3, linewidth=1)

    ax.set_xlabel(f"{args.model_a} Score", fontsize=16)
    ax.set_ylabel(f"{args.model_b} Score", fontsize=16)
    ax.set_title(
        f"{args.model_a} vs {args.model_b} ({args.preference})\n"
        rf"$\tau={tau:.3f}$, $p={p_value:.2e}$, $n={len(common_uris)}$",
        fontsize=20,
    )
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", dpi=150)
    plt.close()


if __name__ == "__main__":
    main()
