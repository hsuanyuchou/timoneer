#!/bin/bash
# Score all unique posts at epochs 0, 9, 18, 36, 72, 144 against all 3 preferences using Gemma 4 31B IT
# Each preference runs sequentially (not parallel) to avoid overloading local vLLM server
# Total: 1,529 posts × 3 preferences = 4,587 API calls

set -e

INPUT_FILE="data/phase2/0-raw/posts-at-epochs-0-9-18-36-72-144.tsv"
OUTPUT_DIR="data/phase2/0-raw-full-gemma"
LOG_DIR="${OUTPUT_DIR}/logs"

# Create directories
mkdir -p "${LOG_DIR}"

echo "Starting Phase 2 post scoring with Gemma 4 31B IT..."
echo "Input file: ${INPUT_FILE}"
echo "Output directory: ${OUTPUT_DIR}"
echo "Log directory: ${LOG_DIR}"
echo ""

# Check input file exists
if [[ ! -f "${INPUT_FILE}" ]]; then
  echo "Error: Input file not found: ${INPUT_FILE}"
  exit 1
fi

# Count total posts
TOTAL_POSTS=$(wc -l < "${INPUT_FILE}")
echo "Total posts to score: ${TOTAL_POSTS}"
echo "Total API calls: $((TOTAL_POSTS * 3)) (3 preferences)"
echo ""

# Score each preference sequentially
for PREF in 8 a f; do
  LOG_BASE="${LOG_DIR}/score-posts-${PREF}"

  echo "=================================================="
  echo "[$(date '+%Y-%m-%d %H:%M:%S' || true)] Scoring preference ${PREF}..."
  echo "=================================================="
  echo ""

  pnpm exec ts-node --ignoreDiagnostics 2345 scripts/score-posts-with-gemma.ts \
    --preference "${PREF}" \
    "${INPUT_FILE}" \
    >> "${LOG_BASE}_cron.out" \
    2>> "${LOG_BASE}_cron.err"

  echo ""
  echo "[OK] Preference ${PREF} completed"
  echo ""
done

echo ""
echo "[OK] All scoring completed!"
echo ""
echo "Check results:"
echo "  - Output files: ls -lh ${OUTPUT_DIR}/scores-*-gemma.jsonl"
echo "  - Log files: ls -lh ${LOG_DIR}/"
echo "  - Check for errors: grep -l 'error' ${LOG_DIR}/*_cron.err"
echo ""
echo "Expected: 3 output files (scores-8-gemma.jsonl, scores-a-gemma.jsonl, scores-f-gemma.jsonl)"
