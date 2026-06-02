#!/bin/bash
#
# Usage: ./analyze.sh

set -e                    # Exit on error
shopt -s inherit_errexit  # Inherit set -e in command substitutions

################################################################################

# Configuration
KEEP_AFTER="2026-05-25T08:39:00Z"   # Keep feeds after this timestamp
KEEP_BEFORE="2026-06-01T08:49:00Z"  # Keep feeds before this timestamp
# MAX_EPOCH=1008  # used in later steps

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW_DIR="${SCRIPT_DIR}/0-raw"
INTERIM_DIR="${SCRIPT_DIR}/1-interim"
PROCESSED_DIR="${SCRIPT_DIR}/2-processed"

# Create directories if they don't exist
mkdir -p "${INTERIM_DIR}"
mkdir -p "${PROCESSED_DIR}"

cat <<HEADER
---------------------------------------
    Phase 2.1 Data Processing
---------------------------------------
Raw data:       ${RAW_DIR}
Interim data:   ${INTERIM_DIR}
Processed data: ${PROCESSED_DIR}

HEADER

echo "#########################################################################"
echo ""
echo "* Step 1: Extracting (epoch, timestamp, alignmentScore, reqId, feedContext, uri, postIndex)..."
echo ""

for f in "${RAW_DIR}"/interaction-*.jsonl; do
  if [[ ! -f "${f}" ]]; then
    continue
  fi

  filename="$(basename "${f}")"
  echo "  Processing ${filename}..."

  # Strip "interaction-" prefix and ".taipei.hsuanyuchou.net.jsonl" suffix
  identifier="${filename#interaction-}"
  identifier="${identifier%.taipei.hsuanyuchou.net.jsonl}"

  # Skip control and random-rM bots — no LLM, no alignmentScore
  if [[ "${identifier}" == bot-0-iS0-* ]] || [[ "${identifier}" == bot-0-iSrM-* ]]; then
    echo "    Skipping (no LLM signals)..."
    continue
  fi

  "${SCRIPT_DIR}/scripts/extract-epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex-from-interactions.py" \
    --t0 "${KEEP_AFTER}" \
    --tn "${KEEP_BEFORE}" \
    "${f}" \
    > "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_${identifier}.tsv"
done

tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_*.tsv" -type f | wc -l || true)
echo ""
echo "* Generated ${tsv_count} TSV files (90 expected: 100 bots minus 10 control/random)"
echo ""
echo "#########################################################################"
