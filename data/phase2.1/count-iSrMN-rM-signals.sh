#!/bin/bash
# Count requestMore signals sent by iSrMN accounts per preference.
# Outputs: rM count, feed-fetch count, and average rM per fetch for each preference.

set -e
shopt -s inherit_errexit

KEEP_BEFORE="2026-06-01T08:49:00Z"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW_DIR="${SCRIPT_DIR}/0-raw"

declare -A PREF_LABELS=(["8"]="P8" ["a"]="P10" ["f"]="P15")

for pref in 8 a f; do
  pref_label="${PREF_LABELS[${pref}]}"

  rm_count=$(cat "${RAW_DIR}"/interaction-bot-"${pref}"-iSrMN-*.jsonl \
    | jq --arg t "${KEEP_BEFORE}" \
        'select(.timestamp < $t) | .message.interactions[] | select(.event == "app.bsky.feed.defs#requestMore") | .reqId' \
    | wc -l || true)

  fetch_count=$(cat "${RAW_DIR}"/interaction-bot-"${pref}"-iSrMN-*.jsonl \
    | jq --arg t "${KEEP_BEFORE}" \
        'select(.timestamp < $t) | .timestamp' \
    | wc -l || true)

  avg=$(awk "BEGIN { printf \"%.2f\", ${rm_count}/${fetch_count} }")

  echo "${pref_label}: ${avg} rM/fetch (${rm_count} rM / ${fetch_count} fetches)"
done
