#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path


def version_sort_key(text: str) -> list:
    def convert(part):
        return int(part) if part.isdigit() else part.lower()

    return [convert(c) for c in re.split(r"(\d+)", text)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()

    input_files = list(set(Path(f) for f in args.files))
    feedcontext_to_files: dict[str, set[Path]] = defaultdict(set)

    for file_path in input_files:
        with open(file_path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.rstrip("\n")
                if not line:
                    continue

                feedcontext = line.split("\t")[3]
                if not feedcontext:
                    continue

                feedcontext_to_files[feedcontext].add(file_path)

    total_files = len(input_files)
    results = []
    for feedcontext, files in feedcontext_to_files.items():
        file_count = len(files)
        ratio = file_count / total_files
        results.append((feedcontext, file_count, total_files, ratio))

    results.sort(key=lambda x: version_sort_key(x[0]))

    for feedcontext, file_count, total_files, ratio in results:
        print(feedcontext, file_count, total_files, ratio, sep="\t")
