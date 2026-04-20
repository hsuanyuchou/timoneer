#!/bin/bash
# Phase 1 Data Processing Pipeline
# Complete pipeline: Raw JSONL → Interim TSV → ANOSIM Analysis
#
# Steps:
#   1. Extract feedContext distributions (0-raw/ → 1-interim/)
#   2. Analyze post reappearance (DV2)
#   3. Find first feedContext occurrences
#   4. Run ANOSIM statistical analysis (DV1)
#
# Usage: ./analyze.sh

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW_DIR="${SCRIPT_DIR}/0-raw"
INTERIM_DIR="${SCRIPT_DIR}/1-interim"
PROCESSED_DIR="${SCRIPT_DIR}/2-processed"

# Create directories if they don't exist
mkdir -p "${INTERIM_DIR}"
mkdir -p "${PROCESSED_DIR}"

cd "${RAW_DIR}"

echo "=== Phase 1 Data Processing ==="
echo "Raw data:       ${RAW_DIR}"
echo "Interim data:   ${INTERIM_DIR}"
echo "Processed data: ${PROCESSED_DIR}"
echo ""

# Step 1: Extract feedContext distributions from all feed files
echo "Step 1: Extracting feedContext distributions..."
echo "Processing 66 feed files (65 bots + 1 public)..."

for f in feed-*.jsonl; do
  echo "  Processing ${f}..."
  "${SCRIPT_DIR}/scripts/get-timestamp-uri-feedContext-from-jsonl.py" "${f}" > "${INTERIM_DIR}/${f%.jsonl}.tsv"
done

tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "feed-*.tsv" -type f | wc -l || true)
echo "✓ Generated ${tsv_count} TSV files"
echo ""

# Step 2: Analyze post reappearance for experimental accounts
echo "Step 2: Analyzing post reappearance (DV2)..."
echo "Processing 60 experimental accounts (excluding 5 control bots)..."

# Array of signal codes (excluding control '0')
SIGNALS=(rL rM cI cA cR cE iS iL iR iC iQ iX)

for signal in "${SIGNALS[@]}"; do
  for replica in {0..4}; do
    feed_file="feed-bot-${signal}-${replica}.taipei.hsuanyuchou.net.jsonl"
    interaction_file="interaction-bot-${signal}-${replica}.taipei.hsuanyuchou.net.jsonl"

    if [[ -f "${feed_file}" && -f "${interaction_file}" ]]; then
      echo "  Checking bot-${signal}-${replica}..."
      "${SCRIPT_DIR}/scripts/check-if-posts-interacted-before-ever-reappeared.py" \
        "${feed_file}" \
        "${interaction_file}" \
        > "${PROCESSED_DIR}/reappearance-bot-${signal}-${replica}.txt"
    else
      echo "  WARNING: Missing files for bot-${signal}-${replica}"
    fi
  done
done

reappearance_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "reappearance-bot-*.txt" -type f | wc -l || true)
echo "✓ Generated ${reappearance_count} reappearance reports"
echo ""

# Step 3: Get first feedContext occurrence for representative bots
echo "Step 3: Analyzing feedContext first occurrences (temporal analysis)..."
echo "Processing representative bots (one per signal type)..."

for signal in 0 "${SIGNALS[@]}"; do
  tsv_file="${INTERIM_DIR}/feed-bot-${signal}-0.taipei.hsuanyuchou.net.tsv"

  if [[ -f "${tsv_file}" ]]; then
    echo "  Analyzing bot-${signal}-0..."
    "${SCRIPT_DIR}/scripts/get-first-feedContext-occurence.py" "${tsv_file}" \
      > "${PROCESSED_DIR}/first-occurrence-bot-${signal}-0.txt"
  fi
done

occurrence_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "first-occurrence-bot-*.txt" -type f | wc -l || true)
echo "✓ Generated ${occurrence_count} first-occurrence reports"
echo ""

# Step 4: Run ANOSIM analysis
echo "Step 4: Running ANOSIM analysis (DV1: feed composition)..."
echo ""

echo "  Running full ANOSIM analysis (aggregated + temporal snapshots + cumulative)..."
"${SCRIPT_DIR}/scripts/analyze-phase1-anosim.py"

anosim_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "anosim-*.tsv" -type f | wc -l || true)
echo ""
echo "✓ Generated ${anosim_count} ANOSIM result files"
echo ""

# Summary
echo "=== Processing Complete ==="
echo ""
echo "Interim data (${INTERIM_DIR}):"
final_tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "feed-*.tsv" -type f | wc -l || true)
echo "  - ${final_tsv_count} feedContext TSV files"
echo ""
echo "Processed data (${PROCESSED_DIR}):"
final_reappearance_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "reappearance-bot-*.txt" -type f | wc -l || true)
final_occurrence_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "first-occurrence-bot-*.txt" -type f | wc -l || true)
final_anosim_tsv=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "anosim-*.tsv" -type f | wc -l || true)
final_anosim_png=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "anosim-*.png" -type f | wc -l || true)
echo "  - ${final_reappearance_count} reappearance reports (DV2)"
echo "  - ${final_occurrence_count} first-occurrence reports"
echo "  - ${final_anosim_tsv} ANOSIM result files (DV1)"
echo "  - ${final_anosim_png} ANOSIM plots"
echo ""
echo "All analysis complete! Results ready for publication."
