#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Read posts TSV from stdin, print URIs of posts that have >=1 embed image URL.

Mirrors the image-URL extraction in score-posts-with-gemma-multimodal.ts
(its summarizeMedia/summarizeViewRecord/summarizePost),
so a URI is printed
iff that script would attach at least one image to the LLM (imageUrls.length > 0).

Usage:
    < data/phase2/0-raw/posts-at-epochs-0-and-144.tsv \\
        python3 scripts/list-posts-with-images.py
"""

import json
import sys


def count_view_record_image_urls(view_record: dict, depth: int) -> int:
    if not isinstance(view_record, dict):
        return 0
    if view_record.get("$type") != "app.bsky.embed.record#viewRecord":
        return 0
    if depth <= 0:
        return 0

    embeds = view_record.get("embeds")
    if not isinstance(embeds, list):
        return 0

    return sum(count_media_image_urls(embed, depth - 1) for embed in embeds)


def count_media_image_urls(embed, depth: int) -> int:
    if not isinstance(embed, dict):
        return 0

    embed_type = embed.get("$type")

    if embed_type == "app.bsky.embed.images#view":
        images = embed.get("images")
        if not isinstance(images, list):
            return 0
        return sum(1 for img in images if isinstance(img, dict) and img.get("fullsize"))

    if embed_type == "app.bsky.embed.video#view":
        return 1 if embed.get("thumbnail") else 0

    if embed_type == "app.bsky.embed.external#view":
        external = embed.get("external")
        if isinstance(external, dict) and external.get("thumb"):
            return 1
        return 0

    if embed_type == "app.bsky.embed.record#view":
        return count_view_record_image_urls(embed.get("record"), depth)

    if embed_type == "app.bsky.embed.recordWithMedia#view":
        media_count = count_media_image_urls(embed.get("media"), depth)
        record = embed.get("record")
        inner = record.get("record") if isinstance(record, dict) else None
        return media_count + count_view_record_image_urls(inner, depth)

    return 0


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue

        parts = line.rstrip("\n").split("\t")
        if len(parts) < 2:
            print(f"Warning: invalid line format, skipping: {line!r}", file=sys.stderr)
            continue

        uri, post_json = parts[0], parts[1]

        try:
            post = json.loads(post_json)
        except json.JSONDecodeError:
            print(
                f"Warning: failed to parse JSON for URI {uri}, skipping",
                file=sys.stderr,
            )
            continue

        if count_media_image_urls(post.get("embed"), depth=1) >= 1:
            print(uri)


if __name__ == "__main__":
    main()
