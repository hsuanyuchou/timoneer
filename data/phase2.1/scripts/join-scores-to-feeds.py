#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
import argparse
import json
import sys
from pathlib import Path


def load_scores(scores_dir: Path, model: str) -> dict[str, float]:
    scores: dict[str, float] = {}

    for pref_code in ["8", "a", "f"]:
        scores_file = scores_dir / f"scores-{pref_code}-{model}.jsonl"
        assert scores_file.exists()

        print(f"Loading scores from: {scores_file}", file=sys.stderr)
        with open(scores_file, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                entry = json.loads(line)
                message = entry["message"]
                uri = message["uri"]
                if message.get("error"):
                    error_msg = message["errorMessage"]
                    assert error_msg.startswith("Expected double-quoted property name in JSON")
                    score = -422
                else:
                    score = message["alignmentScore"]
                if uri not in scores:
                    scores[uri] = {}
                scores[uri][pref_code] = score

    print(f"Loaded scores for {len(scores)} unique URIs", file=sys.stderr)
    return scores


def process_feed_file(
    feed_file: Path,
    gemma_scores: dict[str, dict[str, float]],
    output_file: Path,
):
    print(f"Processing: {feed_file.name}", file=sys.stderr)

    with open(feed_file, "r") as f_in, open(output_file, "w") as f_out:
        for line in f_in:
            line = line.strip()
            if not line:
                continue

            parts = line.split("\t")
            assert len(parts) == 5
            epoch, timestamp, req_id, feed_context, uri = parts

            gemma_uri_scores = gemma_scores[uri]
            gemma_8 = gemma_uri_scores["8"]
            gemma_a = gemma_uri_scores["a"]
            gemma_f = gemma_uri_scores["f"]

            f_out.write(
                f"{epoch}\t{timestamp}\t{req_id}\t{feed_context}\t{uri}\t"
                f"{gemma_8}\t{gemma_a}\t{gemma_f}\n"
            )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--feeds-dir",
        type=Path,
        required=True,
        help="Directory with epoch-timestamp-reqId-feedContext-uri_*.tsv files",
    )
    parser.add_argument(
        "--gemma-scores-dir",
        type=Path,
        required=True,
        help="Directory with scores-*-gemma.jsonl files",
    )
    parser.add_argument("--output-dir", type=Path, required=True)

    args = parser.parse_args()

    assert args.feeds_dir.is_dir()
    assert args.gemma_scores_dir.is_dir()
    assert args.output_dir.is_dir()

    feed_files = sorted(
        args.feeds_dir.glob("epoch-timestamp-reqId-feedContext-uri_*.tsv")
    )
    assert feed_files

    print("Loading Gemma alignment scores...", file=sys.stderr)
    gemma_scores = load_scores(args.gemma_scores_dir, "gemma")
    assert gemma_scores

    print(f"\nProcessing {len(feed_files)} feed files...", file=sys.stderr)
    for feed_file in feed_files:

        suffix = feed_file.name[len("epoch-timestamp-reqId-feedContext-uri_") :]
        output_name = (
            f"epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_{suffix}"
        )

        output_file = args.output_dir / output_name
        process_feed_file(feed_file, gemma_scores, output_file)
        print(f"  → {output_file.name}", file=sys.stderr)

    print(f"\n[Done] All files processed.", file=sys.stderr)


if __name__ == "__main__":
    main()
