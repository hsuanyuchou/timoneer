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
echo "* Step 1.1: Extracting feeds..."
echo ""

for f in "${RAW_DIR}"/feed-*.jsonl; do
  if [[ ! -f "${f}" ]]; then
    continue
  fi

  filename="$(basename "${f}")"
  identifier="${filename#feed-}"
  identifier="${identifier%.taipei.hsuanyuchou.net.jsonl}"
  identifier="${identifier%.jsonl}"

  echo "  Processing ${identifier}..."

  "${SCRIPT_DIR}/scripts/extract-epoch-timestamp-reqId-feedContext-uri-from-feeds.py" \
    --t0 "${KEEP_AFTER}" \
    --tn "${KEEP_BEFORE}" \
    "${f}" \
    > "${INTERIM_DIR}/epoch-timestamp-reqId-feedContext-uri_${identifier}.tsv"
done

tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-reqId-feedContext-uri_*.tsv" -type f | wc -l || true)
(( tsv_count == 101 )) || { 
  echo "ERROR: expected 101 feed TSV files, got ${tsv_count}";
  exit 1; 
}

echo ""
echo "#########################################################################"
echo ""
echo "* Step 1.2: Extracting interactions..."
echo ""

for f in "${RAW_DIR}"/interaction-*.jsonl; do
  if [[ ! -f "${f}" ]]; then
    continue
  fi

  filename="$(basename "${f}")"
  identifier="${filename#interaction-}"
  identifier="${identifier%.taipei.hsuanyuchou.net.jsonl}"

  if [[ "${identifier}" == bot-0-iS0-* ]] || [[ "${identifier}" == bot-0-iSrM-* ]]; then
    echo "  Skipping ${identifier} (no LLM signals)..."
    continue
  fi

  echo "  Processing ${identifier}..."

  "${SCRIPT_DIR}/scripts/extract-epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex-from-interactions.py" \
    --t0 "${KEEP_AFTER}" \
    --tn "${KEEP_BEFORE}" \
    "${f}" \
    > "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_${identifier}.tsv"
done

tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_*.tsv" -type f | wc -l || true)
(( tsv_count == 90 )) || {
  echo "ERROR: expected 90 interaction TSV files, got ${tsv_count}";
  exit 1;
}

echo ""
echo "#########################################################################"
echo ""
echo "* Step 1.3: Joining Gemma scores to feed TSVs..."
echo ""

"${SCRIPT_DIR}/scripts/join-scores-to-feeds.py" \
  --feeds-dir "${INTERIM_DIR}" \
  --gemma-scores-dir "${SCRIPT_DIR}/0-raw-full-gemma" \
  --output-dir "${INTERIM_DIR}"

joined_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_*.tsv" -type f | wc -l || true)
(( joined_count == 101 )) || {
  echo "ERROR: expected 101 joined TSV files, got ${joined_count}";
  exit 1;
}

echo ""
echo "#########################################################################"
echo ""
echo "* Step 2: Plotting best-of-feed alignment trajectories..."
echo ""

declare -A COND_LABELS=(
  ["00rM"]="rM top1, no iS"
  ["iSrMrL"]="rM top1 + rL btm1"
  ["iSrM"]="rM top1"
  ["iSrM3"]="rM top3"
  ["iSrM5"]="rM top5"
  ["iSrMN"]="rM topN"
)
declare -A PREF_LABELS=(
  ["8"]="P8"
  ["a"]="P10"
  ["f"]="P15"
)

for cond in 00rM iSrMrL iSrM iSrM3 iSrM5 iSrMN; do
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
(( traj_count == 18 )) || {
  echo "ERROR: expected 18 trajectory plots, got ${traj_count}";
  exit 1;
}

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
    --condition "iSrMrL" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrMrL-"*.tsv \
    --condition "iSrM" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrM-"*.tsv \
    --condition "iSrM3" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrM3-"*.tsv \
    --condition "iSrM5" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrM5-"*.tsv \
    --condition "iSrMN" \
      "${INTERIM_DIR}/epoch-timestamp-alignmentScore-reqId-feedContext-uri-postIndex_bot-${pref}-iSrMN-"*.tsv \
    > "${FIGURES_DIR}/violin-best-of-feed-by-condition-${pref}.png"
done

violin_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "violin-best-of-feed-by-condition-*.png" -type f | wc -l || true)
(( violin_count == 3 )) || {
  echo "ERROR: expected 3 violin plots, got ${violin_count}";
  exit 1;
}

echo ""
echo "#########################################################################"
echo ""
echo "* Step 4.1: Plotting full-feed alignment ECDFs..."
echo ""

declare -A SCORER=(
  ["8"]="gemma8"
  ["a"]="gemmaa"
  ["f"]="gemmaf"
)

for cond in 00rM iSrMrL iSrM iSrM3 iSrM5 iSrMN; do
  for pref in 8 a f; do
    pref_label="${PREF_LABELS[${pref}]}"
    cond_label="${COND_LABELS[${cond}]}"
    scorer="${SCORER[${pref}]}"

    echo "    Plotting ${pref_label} ${cond_label}..."

    "${SCRIPT_DIR}/scripts/plot-ecdf-multi-epoch.py" \
      --scorer "${scorer}" \
      --epochs "0,144,288,1008" \
      --title "Full-Feed Alignment ${pref_label} (${cond_label})" \
      "${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_bot-"${pref}"-"${cond}"-*.tsv \
      > "${FIGURES_DIR}/ecdf-multi-epoch-${pref}-${cond}.png"
  done
done

ecdf_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "ecdf-multi-epoch-*.png" -type f | wc -l || true)
(( ecdf_count == 18 )) || {
  echo "ERROR: expected 18 ECDF plots, got ${ecdf_count}";
  exit 1;
}

echo ""
echo "#########################################################################"
echo ""
echo "* Step 4.2: Plotting full-feed alignment stacked bar charts..."
echo ""

for cond in 00rM iSrMrL iSrM iSrM3 iSrM5 iSrMN; do
  for pref in 8 a f; do
    pref_label="${PREF_LABELS[${pref}]}"
    cond_label="${COND_LABELS[${cond}]}"
    scorer="${SCORER[${pref}]}"

    echo "    Plotting ${pref_label} ${cond_label}..."

    "${SCRIPT_DIR}/scripts/plot-stacked-bar-multi-epoch.py" \
      --scorer "${scorer}" \
      --epochs "0,9,18,36,72,144,288,1008" \
      --title "Full-Feed Alignment ${pref_label} (${cond_label})" \
      "${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_bot-"${pref}"-"${cond}"-*.tsv \
      > "${FIGURES_DIR}/stacked-bar-multi-epoch-${pref}-${cond}.png"
  done
done

stacked_bar_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "stacked-bar-multi-epoch-*.png" -type f | wc -l || true)
(( stacked_bar_count == 18 )) || {
  echo "ERROR: expected 18 stacked bar plots, got ${stacked_bar_count}";
  exit 1;
}

echo ""
echo "#########################################################################"
echo ""
echo "* Step 5: Plotting mean full-feed alignment over epoch by condition..."
echo ""

declare -A SCORER=(
  ["8"]="gemma8"
  ["a"]="gemmaa"
  ["f"]="gemmaf"
)

for pref in 8 a f; do
  pref_label="${PREF_LABELS[${pref}]}"
  scorer="${SCORER[${pref}]}"

  echo "    Plotting ${pref_label}..."

  "${SCRIPT_DIR}/scripts/plot-full-feed-alignment-over-time.py" \
    --scorer "${scorer}" \
    --max-epoch "${MAX_EPOCH}" \
    --title "Full-Feed Alignment Over Time (${pref_label})" \
    --condition "00rM" \
      "${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_bot-"${pref}"-00rM-*.tsv \
    --condition "iSrMrL" \
      "${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_bot-"${pref}"-iSrMrL-*.tsv \
    --condition "iSrM" \
      "${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_bot-"${pref}"-iSrM-*.tsv \
    --condition "iSrM3" \
      "${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_bot-"${pref}"-iSrM3-*.tsv \
    --condition "iSrM5" \
      "${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_bot-"${pref}"-iSrM5-*.tsv \
    --condition "iSrMN" \
      "${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri-gemma8-gemmaa-gemmaf_bot-"${pref}"-iSrMN-*.tsv \
    > "${FIGURES_DIR}/full-feed-alignment-over-time-${pref}.png"
done

traj_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "full-feed-alignment-over-time-*.png" -type f | wc -l || true)
(( traj_count == 3 )) || {
  echo "ERROR: expected 3 trajectory plots, got ${traj_count}";
  exit 1;
}

echo ""
echo "#########################################################################"
