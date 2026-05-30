#!/bin/bash

set -e
shopt -s inherit_errexit

MAX_JOBS=8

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
echo "Generating Jaccard Self-Overlap Plots"
echo "  (Running up to ${MAX_JOBS} jobs in parallel)"
echo "=========================================="
echo ""

# Counter for job tracking
total_jobs=0
declare -a job_pids=()

################################################################################
# Generate plot for public observer

total_jobs=$((total_jobs + 1))
input_file="${INTERIM_DIR}/epoch-timestamp-feedContext-uri_public.tsv"
output_file="${FIGURES_DIR}/jaccard-self-public.png"

if [[ -f "${input_file}" ]]; then
  (
    "${SCRIPT_DIR}/scripts/plot-jaccard-self-overlap.py" \
      "${input_file}" \
      --title "Self-Overlap: Public Observer (Unauthenticated)" \
      > "${output_file}" && \
    echo "  [DONE ${total_jobs}/66] public observer"
  ) &

  job_pids+=($!)
else
  echo "  [SKIP ${total_jobs}/66] public observer: Input file not found"
fi

################################################################################
# Generate plots for all bots

for signal in "${SIGNALS[@]}"; do
  signal_name="${SIGNAL_NAMES[${signal}]}"

  for replica in {0..4}; do
    total_jobs=$((total_jobs + 1))

    input_file="${INTERIM_DIR}/epoch-timestamp-feedContext-uri_bot-${signal}-${replica}.taipei.hsuanyuchou.net.tsv"
    output_file="${FIGURES_DIR}/jaccard-self-bot-${signal}-${replica}.png"
    title="Self-Overlap: ${signal_name} Bot ${signal}-${replica}"

    if [[ ! -f "${input_file}" ]]; then
      echo "  [SKIP ${total_jobs}/66] bot-${signal}-${replica}: Input file not found"
      continue
    fi

    (
      "${SCRIPT_DIR}/scripts/plot-jaccard-self-overlap.py" \
        "${input_file}" \
        --title "${title}" \
        > "${output_file}" && \
      echo "  [DONE ${total_jobs}/66] bot-${signal}-${replica}"
    ) &

    job_pids+=($!)

    # Limit parallel jobs
    while (( $(jobs -r | wc -l || true) >= MAX_JOBS )); do
      sleep 0.1
    done
  done
done

################################################################################

# Wait for all background jobs to complete
echo ""
echo "Waiting for all jobs to complete..."
wait

# Count successful outputs
success_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "jaccard-self-*.png" -type f | wc -l || true)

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
echo "Generating Self-Overlap Violin Plots"
echo "=========================================="
echo ""

DELTA_VALUES=(1 4 16 64)

for delta in "${DELTA_VALUES[@]}"; do
  echo "  Generating violin plot for delta=${delta}..."

  if "${SCRIPT_DIR}/scripts/plot-jaccard-self-overlap-per-group.py" \
    --delta "${delta}" \
    --group "Public" "${INTERIM_DIR}/epoch-timestamp-feedContext-uri_public.tsv" \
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
    > "${FIGURES_DIR}/jaccard-violin-self-overlap-delta${delta}.png"; then
    echo "  [DONE] delta=${delta}"
  else
    echo "  [FAIL] delta=${delta}: Script failed" >&2
  fi
done

echo ""
echo "Violin plots generated for delta values: ${DELTA_VALUES[*]}"
echo ""
echo "=========================================="

echo ""
echo "=========================================="
echo "Generating Self-Overlap Decay vs. Time Lag Plot"
echo "=========================================="
echo ""

if "${SCRIPT_DIR}/scripts/plot-jaccard-self-overlap-v-lag.py" \
  --group "Public"             "${INTERIM_DIR}/epoch-timestamp-feedContext-uri_public.tsv" \
  --group "Control"            "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-0-*.taipei.hsuanyuchou.net.tsv \
  --group "requestLess"        "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-rL-*.taipei.hsuanyuchou.net.tsv \
  --group "requestMore"        "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-rM-*.taipei.hsuanyuchou.net.tsv \
  --group "clickthroughItem"   "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-cI-*.taipei.hsuanyuchou.net.tsv \
  --group "clickthroughAuthor" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-cA-*.taipei.hsuanyuchou.net.tsv \
  --group "clickthroughReposter" "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-cR-*.taipei.hsuanyuchou.net.tsv \
  --group "clickthroughEmbed"  "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-cE-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionSeen"    "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iS-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionLike"    "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iL-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionRepost"  "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iR-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionReply"   "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iC-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionQuote"   "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iQ-*.taipei.hsuanyuchou.net.tsv \
  --group "interactionShare"   "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_bot-iX-*.taipei.hsuanyuchou.net.tsv \
  > "${FIGURES_DIR}/jaccard-self-overlap-v-lag.png"; then
  echo "[DONE] Decay plot saved to: ${FIGURES_DIR}/jaccard-self-overlap-v-lag.png"
else
  echo "[FAIL] Decay plot failed" >&2
fi

echo ""
echo "=========================================="
