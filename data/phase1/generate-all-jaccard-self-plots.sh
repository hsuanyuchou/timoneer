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
