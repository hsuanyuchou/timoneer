#!/bin/bash
# Extract JSONL records containing U+2028/U+2029 (Unicode line separators that
# Node.js readline splits on) into a patch file with those chars JSON-escaped,
# so score-full-feed-with-gemma.sh can pick it up on the next run.

set -e
shopt -s inherit_errexit

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW_DIR="${SCRIPT_DIR}/../data/phase2.1/0-raw"
OUTPUT="${RAW_DIR}/feed-extra-u2028-escaped.jsonl"

touch "${OUTPUT}"

for f in "${RAW_DIR}"/feed-*.jsonl; do
  [[ "$(basename "${f}")" == "feed-extra-u2028-escaped.jsonl" ]] && continue
  # grep -U matches raw bytes; U+2028/U+2029 are \xe2\x80\xa8 / \xe2\x80\xa9 in UTF-8
  if grep -qU $'\xe2\x80\xa8' "${f}" || grep -qU $'\xe2\x80\xa9' "${f}"; then
    echo "Found in $(basename "${f}")" >&2
    grep -U $'\xe2\x80\xa8\|\xe2\x80\xa9' "${f}" >> "${OUTPUT}"
  fi
done

line_count=$(wc -l < "${OUTPUT}" || true)
echo "${line_count} raw lines extracted" >&2

# Escape U+2028 and U+2029 in-place so Node.js readline does not split on them
sed -i 's/\xe2\x80\xa8/\\u2028/g; s/\xe2\x80\xa9/\\u2029/g' "${OUTPUT}"

echo "Done. Output: ${OUTPUT}"
