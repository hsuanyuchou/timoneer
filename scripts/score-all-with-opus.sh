#!/bin/bash
# Score all Phase 2 feeds (100 bots + 1 public) against all 3 preferences using Opus 4.7
# Each feed × preference combination runs in parallel background process
# Total: 101 feeds × 3 preferences = 303 background jobs

set -e

FEED_DIR="data/phase2/0-raw"
LOG_DIR="data/phase2/0-raw-extra-opus/logs"

# Create log directory
mkdir -p "${LOG_DIR}"

echo "Starting Phase 2 feed scoring with Claude Opus 4.7..."
echo "Feed directory: ${FEED_DIR}"
echo "Log directory: ${LOG_DIR}"
echo ""

# Find all feed files
FEED_FILES=$(ls "${FEED_DIR}"/feed-*.jsonl)
TOTAL_FEEDS=$(echo "${FEED_FILES}" | wc -l)

echo "Found ${TOTAL_FEEDS} feed files"
echo "Will launch $((TOTAL_FEEDS * 3)) background jobs (3 preferences per feed)"
echo "Max parallel jobs: 30"
echo ""

MAX_PARALLEL=30
JOB_COUNT=0
LAUNCHED_COUNT=0

for FEED_FILE in ${FEED_FILES}; do
  # Extract base filename (e.g., "feed-bot-0-0-0.taipei.hsuanyuchou.net.jsonl" -> "bot-0-0-0.taipei.hsuanyuchou.net")
  BASENAME=$(basename "${FEED_FILE}" .jsonl)
  BASENAME=${BASENAME#feed-}

  # Launch 3 jobs (one per preference) for this feed file
  for PREF in 8 a f; do
    # Wait if we've reached max parallel jobs
    while [ "$(jobs -r | wc -l)" -ge "${MAX_PARALLEL}" ]; do
      sleep 1
    done

    LOG_BASE="${LOG_DIR}/${BASENAME}_${PREF}"

    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Launching job $((LAUNCHED_COUNT + 1))/303: ${BASENAME} with preference ${PREF}"

    pnpm exec ts-node --ignoreDiagnostics 2345 scripts/score-feeds-with-opus.ts \
      --preference "${PREF}" \
      "${FEED_FILE}" \
      >> "${LOG_BASE}_cron.out" \
      2>> "${LOG_BASE}_cron.err" &

    LAUNCHED_COUNT=$((LAUNCHED_COUNT + 1))
  done
done

# Wait for all remaining jobs to complete
echo ""
echo "All jobs launched. Waiting for remaining jobs to complete..."
wait

echo ""
echo "✅ All ${LAUNCHED_COUNT} jobs completed!"
echo ""
echo "Check results:"
echo "  - Output files: ls -lh data/phase2/0-raw-extra-opus/interaction-*-opus.jsonl | wc -l"
echo "  - Log files: ls -lh ${LOG_DIR}/"
echo "  - Check for errors: grep -l 'Error' ${LOG_DIR}/*_cron.err"
echo ""
echo "Expected: 303 output files (101 feeds × 3 preferences)"
