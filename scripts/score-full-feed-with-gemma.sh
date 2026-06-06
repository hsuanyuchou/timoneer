#!/bin/bash
#
# Score all unique posts seen by Phase 2.1 bots (epochs 0--1008) against all 3 preferences using google/gemma-4-31B-it

set -e                    # Exit on error
set -o pipefail           # Propagate failures through pipelines
shopt -s inherit_errexit  # Inherit set -e in command substitutions

FEED_DIR="data/phase2.1/0-raw"
INTERIM_DIR="data/phase2.1/1-interim"
OUTPUT_DIR="data/phase2.1/0-raw-full-gemma"
LOG_DIR="${OUTPUT_DIR}/logs"
URIS_FILE="${INTERIM_DIR}/uris-to-be-scored.tsv"

mkdir -p "${LOG_DIR}"

echo "#########################################################################"
echo ""
echo "Step 1: Generate to-be-scored URIs from 1-interim/feed*.tsv"
echo ""

if [[ -f "${URIS_FILE}" ]]; then
  echo "Using existing URIs file: ${URIS_FILE}"
else
  echo "Generating ${URIS_FILE} from 1-interim feed files..."
  cat "${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri*.tsv \
    | cut -f 5 \
    | sort -u \
    > "${URIS_FILE}"
fi

TOTAL_URIS=$(wc -l < "${URIS_FILE}")
EXPECTED_URIS=183662
if [[ "${TOTAL_URIS}" -ne "${EXPECTED_URIS}" ]]; then
  echo "ERROR: Expected ${EXPECTED_URIS} unique URIs but found ${TOTAL_URIS}"
  exit 1
fi

echo ""
echo "Total URIs to score: ${TOTAL_URIS}"
echo "Total API calls (max): $((TOTAL_URIS * 3)) (3 preferences)"
echo ""
echo "#########################################################################"
echo ""
echo "Step 2: Score all 3 preferences in parallel"
echo ""

PIDS=()
for PREF in 8 a f; do
  LOG_BASE="${LOG_DIR}/score-posts-${PREF}"

  echo "=================================================="
  echo "[$(date '+%Y-%m-%d %H:%M:%S' || true)] Launching preference ${PREF} in background..."
  echo "=================================================="

  pnpm exec ts-node --ignoreDiagnostics 2345 scripts/score-full-feed-with-gemma.ts \
    --preference "${PREF}" \
    --uris-file "${URIS_FILE}" \
    "${FEED_DIR}" \
    >> "${LOG_BASE}_cron.out" \
    2>> "${LOG_BASE}_cron.err" &

  PIDS+=($!)
done

echo ""
echo "All 3 preference jobs launched. Waiting for completion..."

FAILED=0
for PID in "${PIDS[@]}"; do
  wait "${PID}" || FAILED=$((FAILED + 1))
done

echo ""
echo "#########################################################################"
echo ""

if [[ "${FAILED}" -gt 0 ]]; then
  echo "ERROR: ${FAILED} of 3 preference job(s) failed. Check log files for details."
  exit 1
fi

echo "[OK] All scoring completed!"
echo ""
echo "Check results:"
echo "  - Output files: ls -lh ${OUTPUT_DIR}/scores-*-gemma.jsonl"
echo "  - Log files:    ls -lh ${LOG_DIR}/"
echo "  - Check errors: grep -l 'error' ${LOG_DIR}/*_cron.err 2>/dev/null || true"
echo ""
echo "Expected: 3 output files (scores-8-gemma.jsonl, scores-a-gemma.jsonl, scores-f-gemma.jsonl)"
