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

SIGNALS=(rL rM cI cA cR cE iS iL iR iC iQ iX)

echo "=========================================="
echo "Generating Between-Group Jaccard Overlap Plots"
echo "=========================================="
echo ""

control_files=()
for replica in {0..4}; do
  file="${INTERIM_DIR}/epoch-timestamp-feedContext-uri_bot-0-${replica}.taipei.hsuanyuchou.net.tsv"
  if [[ -f "${file}" ]]; then
    control_files+=("${file}")
  fi
done

if [[ ${#control_files[@]} -lt 1 ]]; then
  echo "ERROR: No control group files found" >&2
  exit 1
fi

echo "Control group: ${#control_files[@]} replicas"
echo ""

job_index=0
declare -A job_pids

for signal in "${SIGNALS[@]}"; do
  job_index=$((job_index + 1))
  signal_name="${SIGNAL_NAMES[${signal}]}"

  treatment_files=()
  for replica in {0..4}; do
    file="${INTERIM_DIR}/epoch-timestamp-feedContext-uri_bot-${signal}-${replica}.taipei.hsuanyuchou.net.tsv"
    if [[ -f "${file}" ]]; then
      treatment_files+=("${file}")
    fi
  done

  if [[ ${#treatment_files[@]} -lt 1 ]]; then
    echo "  [SKIP ${job_index}/12] ${signal}: No treatment files found"
    continue
  fi

  echo "  [job ${job_index}/12] ${#treatment_files[@]} ${signal} x ${#control_files[@]} control..."

  (
    if "${SCRIPT_DIR}/scripts/plot-jaccard-between-group-overlap.py" \
      --treatment "${treatment_files[@]}" \
      --control "${control_files[@]}" \
      --title "${signal_name} vs. Control" \
      > "${FIGURES_DIR}/jaccard-between-${signal}-control.png"; then
      echo "  [job ${job_index}/12] ${signal}: Done"
      exit 0
    else
      echo "  [job ${job_index}/12] ${signal}: Failed" >&2
      exit 1
    fi
  ) &

  job_pids[${signal}]=$!
done

success_count=0
total_jobs=${#job_pids[@]}
for signal in "${!job_pids[@]}"; do
  pid=${job_pids[${signal}]}
  if wait "${pid}"; then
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
echo "Generating Violin Plot (All Groups vs Control)"
echo "=========================================="
echo ""

"${SCRIPT_DIR}/scripts/plot-jaccard-between-group-overlap-per-group.py" \
  --control "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-0-*.taipei.hsuanyuchou.net.tsv \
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
  > "${FIGURES_DIR}/jaccard-violin-between-groups.png"

echo "[DONE] Violin plot saved to: ${FIGURES_DIR}/jaccard-violin-between-groups.png"
echo ""
echo "=========================================="
