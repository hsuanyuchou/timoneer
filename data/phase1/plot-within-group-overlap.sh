#!/bin/bash

set -e
shopt -s inherit_errexit

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INTERIM_DIR="${SCRIPT_DIR}/1-interim"
FIGURES_DIR="${SCRIPT_DIR}/3-figures"

if [[ ! -d "${INTERIM_DIR}" ]]; then
  echo "ERROR: Interim directory not found: ${INTERIM_DIR}" >&2
  exit 1
fi

mkdir -p "${FIGURES_DIR}"

declare -A SIGNAL_NAMES=(
  [0]="Control (No Signal)"
  [rL]="requestLess"
  [rM]="requestMore"
  [cI]="clickthroughItem"
  [cA]="clickthroughAuthor"
  [cR]="clickthroughReposter"
  [cE]="clickthroughEmbed"
  [iS]="interactionSeen"
  [iL]="interactionLike"
  [iR]="interactionRepost"
  [iC]="interactionReply"
  [iQ]="interactionQuote"
  [iX]="interactionShare"
)

SIGNALS=(0 rL rM cI cA cR cE iS iL iR iC iQ iX)

echo "=========================================="
echo "Generating Within-Group Jaccard Overlap Plots"
echo "=========================================="
echo ""

total_jobs=0
declare -a pids=()
declare -a job_signals=()

for signal in "${SIGNALS[@]}"; do
  signal_name="${SIGNAL_NAMES[${signal}]}"

  input_files=()
  for replica in {0..4}; do
    file="${INTERIM_DIR}/epoch-timestamp-feedContext-uri_bot-${signal}-${replica}.taipei.hsuanyuchou.net.tsv"
    if [[ -f "${file}" ]]; then
      input_files+=("${file}")
    fi
  done

  if [[ ${#input_files[@]} -lt 2 ]]; then
    echo "  [SKIP] ${signal}: Need at least 2 replicas, found ${#input_files[@]}"
    continue
  fi

  output_file="${FIGURES_DIR}/jaccard-within-group-${signal}.png"
  title="Within-Group Overlap: ${signal_name}"

  echo "  [START] ${signal}: Computing overlap for ${#input_files[@]} replicas..."

  (
    if "${SCRIPT_DIR}/scripts/plot-jaccard-within-group-overlap.py" \
      "${input_files[@]}" \
      --title "${title}" \
      > "${output_file}"; then
      echo "  [DONE] ${signal}"
    else
      echo "  [FAIL] ${signal}: Script failed" >&2
      exit 1
    fi
  ) &

  pids+=($!)
  job_signals+=("${signal}")
  total_jobs=$((total_jobs + 1))
done

echo ""
echo "Waiting for ${total_jobs} parallel jobs to complete..."
echo ""

success_count=0
for i in "${!pids[@]}"; do
  if wait "${pids[${i}]}"; then
    success_count=$((success_count + 1))
  fi
done

echo ""
echo "=========================================="
echo "Summary"
echo "=========================================="
echo "Total plots attempted: ${total_jobs}"
echo "Successfully generated: ${success_count}"
echo "Failed: $((total_jobs - success_count))"
echo ""
echo "Output directory: ${FIGURES_DIR}"
echo "=========================================="

echo ""
echo "=========================================="
echo "Generating Violin Plot (All Groups)"
echo "=========================================="
echo ""

"${SCRIPT_DIR}/scripts/plot-jaccard-within-group-overlap-per-group.py" \
  --group "Control" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-0-*.taipei.hsuanyuchou.net.tsv \
  --group "requestLess" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-rL-*.taipei.hsuanyuchou.net.tsv \
  --group "requestMore" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-rM-*.taipei.hsuanyuchou.net.tsv \
  --group "clickthroughItem" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-cI-*.taipei.hsuanyuchou.net.tsv \
  --group "clickthroughAuthor" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-cA-*.taipei.hsuanyuchou.net.tsv \
  --group "clickthroughReposter" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-cR-*.taipei.hsuanyuchou.net.tsv \
  --group "clickthroughEmbed" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-cE-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionSeen" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iS-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionLike" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iL-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionRepost" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iR-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionReply" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iC-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionQuote" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iQ-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionShare" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iX-*.taipei.hsuanyuchou.net.tsv \
  > "${FIGURES_DIR}/jaccard-violin-within-groups.png"

echo "[DONE] Violin plot saved to: ${FIGURES_DIR}/jaccard-violin-within-groups.png"
echo ""
echo "=========================================="
