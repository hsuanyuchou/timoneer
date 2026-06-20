#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Assert text-only and multimodal Gemma scores agree on media-free posts.

Sanity check before comparing multimodal vs text-only Gemma scoring: any post
*without* media content feeds the exact same (text-only) input to both
pipelines, so its alignmentScore must be identical. A mismatch would mean
run-to-run nondeterminism is confounding the comparison; an exact match
confirms the later image-effect comparison is sound.

For each preference in {8, a, f}, compares score_textonly(post, pref) against
score_multimodal(post, pref) for every post in posts-at-epochs-0-and-144.tsv
that is NOT listed in posts-at-epochs-0-and-144-with-image-urls.tsv.

Exits non-zero if any compared score is missing or mismatched.
"""

import argparse
import json
import sys
from pathlib import Path

PREFERENCES = ("8", "a", "f")


def read_uri_column(path: Path) -> list[str]:
    """Read the first tab-separated field of each non-blank line."""
    if not path.is_file():
        raise FileNotFoundError(f"missing file: {path}")
    uris = []
    with path.open() as f:
        for line in f:
            uri = line.split("\t", 1)[0].strip()
            if uri:
                uris.append(uri)
    return uris


def load_scores(path: Path) -> dict[str, float]:
    """Map post uri -> alignmentScore from a Gemma scores JSONL file."""
    if not path.is_file():
        raise FileNotFoundError(f"missing scores file: {path}")
    scores: dict[str, float] = {}
    with path.open() as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            message = obj["message"]
            uri = message["uri"]
            # Skip error entries (e.g. multimodal image-fetch 404s); these have
            # no alignmentScore and are always media posts, excluded anyway.
            if "alignmentScore" not in message:
                continue
            score = message["alignmentScore"]
            if uri in scores and scores[uri] != score:
                print(
                    f"  WARN {path.name}:{lineno} duplicate uri {uri} "
                    f"with differing score {scores[uri]} -> {score}",
                    file=sys.stderr,
                )
            scores[uri] = score
    return scores


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--posts",
        type=Path,
        required=True,
        help="data/phase2/0-raw/posts-at-epochs-0-and-144.tsv",
    )
    parser.add_argument(
        "--images",
        type=Path,
        required=True,
        help="data/phase2/1-interim/posts-at-epochs-0-and-144-with-image-urls.tsv",
    )
    parser.add_argument(
        "--textonly-dir",
        type=Path,
        required=True,
        help="data/phase2/0-raw-full-gemma",
    )
    parser.add_argument(
        "--mm-dir",
        type=Path,
        required=True,
        help="data/phase2/0-raw-full-gemma-multimodal",
    )
    args = parser.parse_args()

    all_uris = set(read_uri_column(args.posts))
    image_uris = set(read_uri_column(args.images))
    nonimage_uris = sorted(all_uris - image_uris)

    print(
        f"posts-at-epochs URIs: {len(all_uris)}  |  with-image URIs: {len(image_uris)}"
        f"  |  media-free (to compare): {len(nonimage_uris)}"
    )
    print()

    overall_ok = True
    for pref in PREFERENCES:
        textonly = load_scores(args.textonly_dir / f"scores-{pref}-gemma.jsonl")
        multimodal = load_scores(args.mm_dir / f"scores-{pref}-gemma-mm.jsonl")

        missing: list[str] = []
        mismatched: list[tuple[str, float, float]] = []
        for uri in nonimage_uris:
            if uri not in textonly or uri not in multimodal:
                missing.append(uri)
                continue
            if textonly[uri] != multimodal[uri]:
                mismatched.append((uri, textonly[uri], multimodal[uri]))

        ok = not missing and not mismatched
        overall_ok = overall_ok and ok
        verdict = "PASS" if ok else "FAIL"
        print(
            f"[pref {pref}] {verdict}: {len(nonimage_uris)} compared, "
            f"{len(missing)} missing, {len(mismatched)} mismatched"
        )
        for uri in missing:
            in_text = uri in textonly
            in_mm = uri in multimodal
            print(f"    MISSING {uri} (text-only={in_text}, multimodal={in_mm})")
        for uri, t, m in mismatched:
            print(f"    MISMATCH {uri}: text-only={t} multimodal={m}")
        print()

    if overall_ok:
        print("OVERALL PASS: media-free posts score identically across pipelines.")
        return 0
    print("OVERALL FAIL: media-free posts diverge between pipelines (see above).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
