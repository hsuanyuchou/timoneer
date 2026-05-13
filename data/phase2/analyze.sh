#!/bin/bash
#
# Usage: ./analyze.sh

set -e                    # Exit on error
shopt -s inherit_errexit  # Inherit set -e in command substitutions

################################################################################

# Configuration
KEEP_AFTER="2026-04-27T06:48:03.023Z"   # Keep feeds after this timestamp
KEEP_BEFORE="2026-04-28T06:58:03.023Z"  # Keep feeds before this timestamp
MAX_EPOCH=144

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW_DIR="${SCRIPT_DIR}/0-raw"
RAW_HAIKU_DIR="${SCRIPT_DIR}/0-raw-extra-haiku"
RAW_OPUS_DIR="${SCRIPT_DIR}/0-raw-extra-opus"
INTERIM_DIR="${SCRIPT_DIR}/1-interim"
PROCESSED_DIR="${SCRIPT_DIR}/2-processed"
FIGURES_DIR="${SCRIPT_DIR}/figures"

# Create directories if they don't exist
mkdir -p "${INTERIM_DIR}"
mkdir -p "${PROCESSED_DIR}"
mkdir -p "${FIGURES_DIR}"

cat <<HEADER
---------------------------------------
    Phase 2 Data Processing
---------------------------------------
Raw data:       ${RAW_DIR}
Interim data:   ${INTERIM_DIR}
Processed data: ${PROCESSED_DIR}
Figures:        ${FIGURES_DIR}

HEADER

echo "#########################################################################"
echo ""
echo "* Step 1: Extracting (epoch, timestamp, reqId, feedContext, uri)..."
echo ""

for f in "${RAW_DIR}"/feed-*.jsonl; do
  if [[ ! -f "${f}" ]]; then
    continue
  fi

  filename="$(basename "${f}")"
  echo "  Processing ${filename}..."

  identifier="${filename#feed-}"
  identifier="${identifier%.jsonl}"

  "${SCRIPT_DIR}/scripts/extract-epoch-timestamp-reqId-feedContext-uri-from-feeds.py" \
    --t0 "${KEEP_AFTER}" \
    --tn "${KEEP_BEFORE}" \
    "${f}" \
    > "${INTERIM_DIR}/epoch-timestamp-reqId-feedContext-uri_${identifier}.tsv"
done

tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-feedContext-uri_*.tsv" -type f | wc -l || true)
echo ""
echo "* Generated ${tsv_count} TSV files"
echo ""
echo "#########################################################################"
echo ""
echo "* Step 2: Extracting (epoch, timestamp, alignmentScore)..."
echo ""

echo "  Processing ${RAW_DIR}..."
for f in "${RAW_DIR}"/interaction-*.jsonl; do
  if [[ ! -f "${f}" ]]; then
    continue
  fi

  filename="$(basename "${f}")"
  echo "  Processing ${filename}..."

  identifier="${filename#interaction-}"
  identifier="${identifier%.jsonl}"

  if [[ "${identifier}" == bot-0-rM* ]]; then
    echo "    Skipping the random group in 0-raw/ (they did not query any LLM)..."
    continue
  fi

  "${SCRIPT_DIR}/scripts/extract-epoch-timestamp-alignmentScore-from-interactions.py" \
    --t0 "${KEEP_AFTER}" \
    --tn "${KEEP_BEFORE}" \
    "${f}" \
    > "${INTERIM_DIR}/epoch-timestamp-alignmentScore_${identifier}.tsv"
done

echo ""
echo "  Processing ${RAW_HAIKU_DIR}..."
for f in "${RAW_HAIKU_DIR}"/interaction-*-haiku.jsonl; do
  if [[ ! -f "${f}" ]]; then
    continue
  fi

  filename="$(basename "${f}")"
  echo "  Processing ${filename}..."

  identifier="${filename#interaction-}"
  identifier="${identifier%-haiku.jsonl}"

  "${SCRIPT_DIR}/scripts/extract-epoch-timestamp-alignmentScore-from-interactions.py" \
    --no-epoch \
    "${f}" \
    > "${INTERIM_DIR}/epoch-timestamp-alignmentScore_${identifier}_haiku.tsv"
done

echo ""
echo "  Processing ${RAW_OPUS_DIR}..."
for f in "${RAW_OPUS_DIR}"/interaction-*-opus.jsonl; do
  if [[ ! -f "${f}" ]]; then
    continue
  fi

  filename="$(basename "${f}")"
  echo "  Processing ${filename}..."

  identifier="${filename#interaction-}"
  identifier="${identifier%-opus.jsonl}"

  "${SCRIPT_DIR}/scripts/extract-epoch-timestamp-alignmentScore-from-interactions.py" \
    --no-epoch \
    "${f}" \
    > "${INTERIM_DIR}/epoch-timestamp-alignmentScore_${identifier}_opus.tsv"
done

tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-alignmentScore_*.tsv" -type f | wc -l || true)
echo ""
echo "* Generated ${tsv_count} alignment score TSV files"
echo ""
echo "#########################################################################"
echo ""
echo "* Step 3: Joining alignment scores to feed files..."
echo ""

feed_tsv_files=("${INTERIM_DIR}"/epoch-timestamp-reqId-feedContext-uri_*.tsv)

if [[ -f "${feed_tsv_files[0]}" ]]; then
  "${SCRIPT_DIR}/scripts/join-scores-to-feeds.py" \
    --scores-dir "${SCRIPT_DIR}/0-raw-extra" \
    --model haiku \
    --output-dir "${INTERIM_DIR}" \
    "${feed_tsv_files[@]}"
else
  echo "  No feed TSV files found to process"
fi

echo ""
echo "#########################################################################"
echo ""
echo "* Step 4: Generating best-of-feed plots..."
echo ""

VIOLIN_SCRIPT="${SCRIPT_DIR}/scripts/plot-violin-best-of-feed.py"
LINEPLOT_SCRIPT="${SCRIPT_DIR}/scripts/plot-alignmentScore-v-epoch.py"

declare -a ad_hoc_groups=(
  "8:Group 8"
  "a:Group 10"
  "f:Group 15"
)
declare -a post_hoc_groups=(
  "public:public:Public Observer"
  "bot-0-0-*:null:Null Group"
  "bot-0-rM-*:random:Random Group"
  "bot-8-*:8:Group 8"
  "bot-a-*:a:Group 10"
  "bot-f-*:f:Group 15"
)
declare -a preferences=("8" "a" "f")
declare -a scorers=("haiku" "opus")
declare -A scorer_labels=(
  ["haiku"]="Haiku"
  ["opus"]="Opus"
)
declare -A pref_labels=(
  ["8"]="P8"
  ["a"]="P10"
  ["f"]="P15"
)

echo "  Generating ad hoc plots (3)..."
for group_spec in "${ad_hoc_groups[@]}"; do
  IFS=':' read -r group group_name <<< "${group_spec}"

  mapfile -t files < <(find "${INTERIM_DIR}" -name "epoch-timestamp-alignmentScore_bot-${group}-*.tsv" ! -name '*_haiku.tsv' ! -name '*_opus.tsv' | sort || true)

  "${VIOLIN_SCRIPT}" \
    --max-epoch "${MAX_EPOCH}" \
    --title "${group_name}'s Best-of-Feed Alignment" \
    "${files[@]}" \
    > "${FIGURES_DIR}/violin-${group}.png"
done

for scorer in "${scorers[@]}"; do
  scorer_name="${scorer_labels[${scorer}]}"
  echo "  Generating post hoc ${scorer} plots (18)..."

  for pref in "${preferences[@]}"; do
    pref_name="${pref_labels[${pref}]}"

    for group_spec in "${post_hoc_groups[@]}"; do
      IFS=':' read -r pattern short_name group_name <<< "${group_spec}"

      mapfile -t files < <(find "${INTERIM_DIR}" -name "epoch-timestamp-alignmentScore_${pattern}-${pref}_${scorer}.tsv" -type f | sort || true)
      if [[ ${#files[@]} -eq 0 ]]; then
        continue
      fi

      title="${group_name}'s Best-of-Feed Alignment with ${pref_name} (${scorer_name})"

      if [[ "${short_name}" == "public" ]]; then
        "${LINEPLOT_SCRIPT}" \
          --max-epoch "${MAX_EPOCH}" \
          --title "${title}" \
          "${files[@]}" \
          > "${FIGURES_DIR}/violin-${short_name}-${scorer}-${pref}.png"
      else
        "${VIOLIN_SCRIPT}" \
          --max-epoch "${MAX_EPOCH}" \
          --title "${title}" \
          "${files[@]}" \
          > "${FIGURES_DIR}/violin-${short_name}-${scorer}-${pref}.png"
      fi
    done
  done
done

violin_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "violin-*.png" -type f | wc -l || true)
echo ""
echo "* Generated ${violin_count} violin plots"

echo ""
echo "#########################################################################"
echo ""
echo "* Step 5: Generating ECDF plots (T=0 vs T=144)..."
echo ""

declare -a groups=(
  "public:public:Public Observer"
  "bot-0-0-*:null:Null Group"
  "bot-0-rM-*:random:Random Group"
  "bot-8-*-*:8:Group 8"
  "bot-a-*-*:a:Group 10"
  "bot-f-*-*:f:Group 15"
)

declare -a scorers=("haiku8" "haikua" "haikuf")
declare -A scorer_labels=(
  ["haiku8"]="P8 (Haiku)"
  ["haikua"]="P10 (Haiku)"
  ["haikuf"]="P15 (Haiku)"
)

for group_spec in "${groups[@]}"; do
  IFS=':' read -r pattern short_name display_name <<< "${group_spec}"

  mapfile -t tsv_files < <(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf_${pattern}.tsv" -type f | sort || true)

  if [[ ${#tsv_files[@]} -eq 0 ]]; then
    echo "  Skipping ${display_name}: no matching files found"
    continue
  fi

  echo "  Processing ${display_name} (${#tsv_files[@]} files)..."

  for scorer in "${scorers[@]}"; do
    pref_label="${scorer_labels[${scorer}]}"
    output_file="${FIGURES_DIR}/ecdf-${short_name}-haiku-${scorer: -1}.png"
    title="${display_name}'s Feed Alignment with ${pref_label}"

    "${SCRIPT_DIR}/scripts/plot-ecdf-t0-vs-t144.py" \
      "${tsv_files[@]}" \
      --scorer "${scorer}" \
      --title "${title}" \
      > "${output_file}"
  done
done

plot_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "ecdf-*-haiku-*.png" -type f | wc -l || true)
echo ""
echo "* Generated ${plot_count} ECDF plots in ${FIGURES_DIR}/"
echo ""
echo "#########################################################################"
echo ""

cat <<SUMMARY
---------------------------------------
       Processing Complete
---------------------------------------

SUMMARY
