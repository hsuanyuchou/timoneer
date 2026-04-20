#!/bin/bash
# Phase 1 Data Processing Pipeline
# Extracts feedContext distributions and analyzes post reappearance

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW_DIR="${SCRIPT_DIR}/raw"
PROCESSED_DIR="${SCRIPT_DIR}/processed"

# Create processed directory if it doesn't exist
mkdir -p "${PROCESSED_DIR}"

cd "${RAW_DIR}"

echo "=== Phase 1 Data Processing ==="
echo "Input directory: ${RAW_DIR}"
echo "Output directory: ${PROCESSED_DIR}"
echo ""

# Step 1: Extract feedContext distributions from all feed files
echo "Step 1: Extracting feedContext distributions..."
echo "Processing 66 feed files (65 bots + 1 public)..."

for f in feed-*.jsonl; do
  echo "  Processing ${f}..."
  uv run "${SCRIPT_DIR}/get-timestamp-uri-feedContext-from-jsonl.py" "${f}" > "${PROCESSED_DIR}/${f%.jsonl}.tsv"
done

tsv_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "feed-*.tsv" -type f | wc -l || true)
echo "✓ Generated ${tsv_count} TSV files"
echo ""

# Step 2: Analyze post reappearance for experimental accounts
echo "Step 2: Analyzing post reappearance..."
echo "Processing 60 experimental accounts (excluding 5 control bots)..."

# Array of signal codes (excluding control '0')
SIGNALS=(rL rM cI cA cR cE iS iL iR iC iQ iX)

for signal in "${SIGNALS[@]}"; do
  for replica in {0..4}; do
    feed_file="feed-bot-${signal}-${replica}.taipei.hsuanyuchou.net.jsonl"
    interaction_file="interaction-bot-${signal}-${replica}.taipei.hsuanyuchou.net.jsonl"

    if [[ -f "${feed_file}" && -f "${interaction_file}" ]]; then
      echo "  Checking bot-${signal}-${replica}..."
      uv run "${SCRIPT_DIR}/check-if-posts-interacted-before-ever-reappeared.py" \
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
echo "Step 3: Analyzing feedContext first occurrences..."
echo "Processing representative bots (one per signal type)..."

for signal in 0 "${SIGNALS[@]}"; do
  tsv_file="${PROCESSED_DIR}/feed-bot-${signal}-0.taipei.hsuanyuchou.net.tsv"

  if [[ -f "${tsv_file}" ]]; then
    echo "  Analyzing bot-${signal}-0..."
    uv run "${SCRIPT_DIR}/get-first-feedContext-occurence.py" "${tsv_file}" \
      > "${PROCESSED_DIR}/first-occurrence-bot-${signal}-0.txt"
  fi
done

occurrence_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "first-occurrence-bot-*.txt" -type f | wc -l || true)
echo "✓ Generated ${occurrence_count} first-occurrence reports"
echo ""

# Summary
echo "=== Processing Complete ==="
echo "Generated files in ${PROCESSED_DIR}:"
final_tsv_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "feed-*.tsv" -type f | wc -l || true)
final_reappearance_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "reappearance-bot-*.txt" -type f | wc -l || true)
final_occurrence_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "first-occurrence-bot-*.txt" -type f | wc -l || true)
echo "  - ${final_tsv_count} feedContext TSV files"
echo "  - ${final_reappearance_count} reappearance reports"
echo "  - ${final_occurrence_count} first-occurrence reports"
echo ""
echo "Next steps:"
echo "  1. Run ANOSIM temporal analysis (need to create analyze-phase1-anosim.py)"
echo "  2. Generate stackplots: cd processed && for f in feed-bot-*.tsv; do uv run ../plot-stackplot-from-tsv.py \"\$f\"; done"
echo "  3. Aggregate reappearance statistics across signal types"
