#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
import argparse
import json
import sys
from pathlib import Path


def load_scores(scores_dir: Path, model: str) -> dict[str, dict[str, float]]:
    scores: dict[str, dict[str, float]] = {}

    preference_codes = ["8", "a", "f"]

    for pref_code in preference_codes:
        scores_file = scores_dir / f"scores-{pref_code}-{model}.jsonl"
        assert scores_file.exists()

        print(f"Loading scores from: {scores_file}", file=sys.stderr)
        with open(scores_file, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                try:
                    entry = json.loads(line)
                    message = entry.get("message", entry)
                    uri = message.get("uri")
                    score = message.get("alignmentScore")

                    if uri and score is not None:
                        if uri not in scores:
                            scores[uri] = {}
                        scores[uri][pref_code] = score
                except json.JSONDecodeError as e:
                    print(f"Warning: Failed to parse line: {e}", file=sys.stderr)
                    continue

    print(f"Loaded scores for {len(scores)} unique URIs", file=sys.stderr)
    return scores


def process_feed_file(
    feed_file: Path,
    haiku_scores: dict[str, dict[str, float]],
    opus_scores: dict[str, dict[str, float]],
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

            epoch = parts[0]
            timestamp = parts[1]
            req_id = parts[2]
            feed_context = parts[3]
            uri = parts[4]

            haiku_uri_scores = haiku_scores.get(uri, {})
            haiku_8 = haiku_uri_scores.get("8", "")
            haiku_a = haiku_uri_scores.get("a", "")
            haiku_f = haiku_uri_scores.get("f", "")

            opus_uri_scores = opus_scores.get(uri, {})
            opus_8 = opus_uri_scores.get("8", "")
            opus_a = opus_uri_scores.get("a", "")
            opus_f = opus_uri_scores.get("f", "")

            gemma_uri_scores = gemma_scores.get(uri, {})
            gemma_8 = gemma_uri_scores.get("8", "")
            gemma_a = gemma_uri_scores.get("a", "")
            gemma_f = gemma_uri_scores.get("f", "")

            f_out.write(
                f"{epoch}\t{timestamp}\t{req_id}\t{feed_context}\t{uri}\t"
                f"{haiku_8}\t{haiku_a}\t{haiku_f}\t"
                f"{opus_8}\t{opus_a}\t{opus_f}\t"
                f"{gemma_8}\t{gemma_a}\t{gemma_f}\n"
            )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "feed_files",
        nargs="+",
        type=Path,
        help="epoch-timestamp-reqId-feedContext-uri_{handle}.tsv",
    )
    parser.add_argument(
        "--haiku-scores-dir",
        type=Path,
        default=Path("data/phase2/0-raw-full-haiku"),
        help="Directory containing Haiku scores JSONL files (default: data/phase2/0-raw-full-haiku)",
    )
    parser.add_argument(
        "--opus-scores-dir",
        type=Path,
        default=Path("data/phase2/0-raw-full-opus"),
        help="Directory containing Opus scores JSONL files (default: data/phase2/0-raw-full-opus)",
    )
    parser.add_argument(
        "--gemma-scores-dir",
        type=Path,
        default=Path("data/phase2/0-raw-full-gemma"),
        help="Directory containing Gemma scores JSONL files (default: data/phase2/0-raw-full-gemma)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/phase2/1-interim"),
        help="Output directory (default: data/phase2/1-interim)",
    )

    args = parser.parse_args()

    print("Loading Haiku alignment scores...", file=sys.stderr)
    haiku_scores = load_scores(args.haiku_scores_dir, "haiku")
    assert haiku_scores

    print("Loading Opus alignment scores...", file=sys.stderr)
    opus_scores = load_scores(args.opus_scores_dir, "opus")
    assert opus_scores

    print("Loading Gemma alignment scores...", file=sys.stderr)
    gemma_scores = load_scores(args.gemma_scores_dir, "gemma")
    assert gemma_scores

    args.output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nProcessing {len(args.feed_files)} feed files...", file=sys.stderr)
    for feed_file in args.feed_files:
        assert feed_file.exists()

        original_name = feed_file.name
        if original_name.startswith("epoch-timestamp-reqId-feedContext-uri_"):
            suffix = original_name[len("epoch-timestamp-reqId-feedContext-uri_") :]
            output_name = f"epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf-opus8-opusa-opusf-gemma8-gemmaa-gemmaf_{suffix}"
        else:
            output_name = f"{feed_file.stem}-with-scores.tsv"

        output_file = args.output_dir / output_name

        process_feed_file(feed_file, haiku_scores, opus_scores, gemma_scores, output_file)
        print(f"  → {output_file.name}", file=sys.stderr)

    print(f"\n[Done] All files processed!", file=sys.stderr)
    print(f"   Output directory: {args.output_dir}", file=sys.stderr)


if __name__ == "__main__":
    main()
