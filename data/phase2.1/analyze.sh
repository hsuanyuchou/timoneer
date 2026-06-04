#!/bin/bash
#
# Usage: ./analyze.sh

set -e                    # Exit on error
shopt -s inherit_errexit  # Inherit set -e in command substitutions

################################################################################

KEEP_AFTER="2026-05-25T08:39:00Z"   # Keep feeds after this timestamp
KEEP_BEFORE="2026-06-01T08:49:00Z"  # Keep feeds before this timestamp
MAX_EPOCH=1008                      # 6 x 24H x 7D = 1008

################################################################################

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW_DIR="${SCRIPT_DIR}/0-raw"
INTERIM_DIR="${SCRIPT_DIR}/1-interim"
PROCESSED_DIR="${SCRIPT_DIR}/2-processed"
FIGURES_DIR="${SCRIPT_DIR}/3-figures"

mkdir -p "${INTERIM_DIR}"
mkdir -p "${PROCESSED_DIR}"
mkdir -p "${FIGURES_DIR}"

cat <<HEADER
################################################################################
                               Phase 2.1 Analysis
################################################################################
HEADER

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
echo ""
echo "* Step 2: Plotting best-of-feed alignment trajectories..."
echo ""

declare -A COND_LABELS=(
  ["00rM"]="rM top1, no iS"
  ["iSrM"]="rM top1"
  ["iSrMrL"]="rM top1 + rL btm1"
  ["iSrM3"]="rM top3"
  ["iSrM5"]="rM top5"
  ["iSrMN"]="rM topN"
)
declare -A PREF_LABELS=(
  ["8"]="P8"
  ["a"]="P10"
  ["f"]="P15"
)

for cond in 00rM iSrM iSrMrL iSrM3 iSrM5 iSrMN; do
  for pref in 8 a f; do
    pref_label="${PREF_LABELS[${pref}]}"
    cond_label="${COND_LABELS[${cond}]}"

    echo "    Plotting ${pref_label} ${cond_label}..."

    "${SCRIPT_DIR}/scripts/plot-best-of-feed-alignment-over-time.py" \
      --max-epoch "${MAX_EPOCH}" \
      --title "Best-of-Feed Alignment ${pref_label} (${cond_label})" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-${cond}-"*.tsv \
      > "${FIGURES_DIR}/best-of-feed-over-time-${pref}-${cond}.png"
  done
done

traj_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "best-of-feed-over-time-*.png" -type f | wc -l || true)
echo ""
echo "* Generated ${traj_count} trajectory plots (18 expected: 6 conditions × 3 preferences) in ${FIGURES_DIR}/"
echo ""
echo "#########################################################################"
echo ""
echo "* Step 3: Plotting violins comparing signal strategies..."
echo ""

declare -A PREF_FULLNAMES=(
  ["8"]="P8"
  ["a"]="P10"
  ["f"]="P15"
)

for pref in 8 a f; do
  pref_label="${PREF_FULLNAMES[${pref}]}"

  echo "    Plotting ${pref_label}..."

  "${SCRIPT_DIR}/scripts/plot-violin-best-of-feed-by-condition.py" \
    --title "Best-of-feed Alignment (${pref_label})" \
    --condition "00rM" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-00rM-"*.tsv \
    --condition "iSrM" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrM-"*.tsv \
    --condition "iSrMrL" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrMrL-"*.tsv \
    --condition "iSrM3" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrM3-"*.tsv \
    --condition "iSrM5" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrM5-"*.tsv \
    --condition "iSrMN" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrMN-"*.tsv \
    > "${FIGURES_DIR}/violin-best-of-feed-by-condition-${pref}.png"
done

violin_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "violin-best-of-feed-by-condition-*.png" -type f | wc -l || true)
echo ""
echo "* Generated ${violin_count} violin plots (3 expected: P8, P10, P15) in ${FIGURES_DIR}/"
echo ""
echo "#########################################################################"
