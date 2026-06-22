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
POSTS_0_144_TSV="${SCRIPT_DIR}/0-raw/posts-at-epochs-0-and-144.tsv"
RAW_BEST_HAIKU_DIR="${SCRIPT_DIR}/0-raw-best-haiku"
RAW_BEST_OPUS_DIR="${SCRIPT_DIR}/0-raw-best-opus"
RAW_FULL_HAIKU_DIR="${SCRIPT_DIR}/0-raw-full-haiku"
RAW_FULL_OPUS_DIR="${SCRIPT_DIR}/0-raw-full-opus"
RAW_FULL_GEMMA_DIR="${SCRIPT_DIR}/0-raw-full-gemma"
RAW_FULL_GEMMA_MM_DIR="${SCRIPT_DIR}/0-raw-full-gemma-multimodal"
RAW_FULL_HYCHOU_DIR="${SCRIPT_DIR}/0-raw-full-hychou"
HYCHOU_SCORES="${RAW_FULL_HYCHOU_DIR}/scores_epochs-0-144_8-a-f_hychou.jsonl"
RAW_FULL_JINYU_DIR="${SCRIPT_DIR}/0-raw-full-jinyu"
JINYU_SCORES="${RAW_FULL_JINYU_DIR}/scores_epochs-0-144_8-a-f_jinyu.jsonl"
INTERIM_DIR="${SCRIPT_DIR}/1-interim"
IMAGE_URIS_TSV="${INTERIM_DIR}/posts-at-epochs-0-and-144-with-image-urls.tsv"
PROCESSED_DIR="${SCRIPT_DIR}/2-processed"
FIGURES_DIR="${SCRIPT_DIR}/3-figures"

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
echo "  Processing ${RAW_BEST_HAIKU_DIR}..."
for f in "${RAW_BEST_HAIKU_DIR}"/interaction-*-haiku.jsonl; do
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
echo "  Processing ${RAW_BEST_OPUS_DIR}..."
for f in "${RAW_BEST_OPUS_DIR}"/interaction-*-opus.jsonl; do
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
    "${feed_tsv_files[@]}" \
    --haiku-scores-dir "${RAW_FULL_HAIKU_DIR}" \
    --opus-scores-dir "${RAW_FULL_OPUS_DIR}" \
    --gemma-scores-dir "${RAW_FULL_GEMMA_DIR}" \
    --output-dir "${INTERIM_DIR}"
fi

echo ""
echo "#########################################################################"
echo ""
echo "* Step 4: Plotting best-of-feed alignment..."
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
echo "* Step 5: Plotting full-feed alignment (T=0 vs T=144)..."
echo ""

declare -a groups=(
  "public:public:Public Observer"
  "bot-0-0-*:null:Null Group"
  "bot-0-rM-*:random:Random Group"
  "bot-8-*-*:8:Group 8"
  "bot-a-*-*:a:Group 10"
  "bot-f-*-*:f:Group 15"
)

declare -a scorers=("haiku8" "haikua" "haikuf" "opus8" "opusa" "opusf" "gemma8" "gemmaa" "gemmaf")
declare -A scorer_labels=(
  ["haiku8"]="P8 (Haiku)"
  ["haikua"]="P10 (Haiku)"
  ["haikuf"]="P15 (Haiku)"
  ["opus8"]="P8 (Opus)"
  ["opusa"]="P10 (Opus)"
  ["opusf"]="P15 (Opus)"
  ["gemma8"]="P8 (Gemma)"
  ["gemmaa"]="P10 (Gemma)"
  ["gemmaf"]="P15 (Gemma)"
)

for group_spec in "${groups[@]}"; do
  IFS=':' read -r pattern short_name display_name <<< "${group_spec}"

  mapfile -t tsv_files < <(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf-opus8-opusa-opusf-gemma8-gemmaa-gemmaf_${pattern}.tsv" -type f | sort || true)

  if [[ ${#tsv_files[@]} -eq 0 ]]; then
    echo "  Skipping ${display_name}: no matching files found"
    continue
  fi

  echo "  Processing ${display_name} (${#tsv_files[@]} files)..."

  for scorer in "${scorers[@]}"; do
    pref_label="${scorer_labels[${scorer}]}"
    model_name="${scorer%?}"
    pref_code="${scorer: -1}"
    output_file="${FIGURES_DIR}/ecdf-${short_name}-${model_name}-${pref_code}.png"
    title="${display_name}'s Feed Alignment with ${pref_label}"

    "${SCRIPT_DIR}/scripts/plot-ecdf-t0-vs-t144.py" \
      "${tsv_files[@]}" \
      --scorer "${scorer}" \
      --title "${title}" \
      > "${output_file}"
  done
done

echo ""
echo "  Plotting multi-epoch Gemma ECDFs (epochs: 0, 9, 18, 36, 72, 144)..."
echo ""

declare -a gemma_scorers=("gemma8" "gemmaa" "gemmaf")

for group_spec in "${groups[@]}"; do
  IFS=':' read -r pattern short_name display_name <<< "${group_spec}"

  mapfile -t tsv_files < <(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf-opus8-opusa-opusf-gemma8-gemmaa-gemmaf_${pattern}.tsv" -type f | sort || true)

  if [[ ${#tsv_files[@]} -eq 0 ]]; then
    echo "  Skipping ${display_name}: no matching files found"
    continue
  fi

  echo "  Processing ${display_name} (${#tsv_files[@]} files)..."

  for scorer in "${gemma_scorers[@]}"; do
    pref_label="${scorer_labels[${scorer}]}"
    pref_code="${scorer: -1}"
    title="${display_name}'s Feed Alignment with ${pref_label}"

    "${SCRIPT_DIR}/scripts/plot-ecdf-multi-epoch.py" \
      "${tsv_files[@]}" \
      --scorer "${scorer}" \
      --epochs "0,9,18,36,72,144" \
      --title "${title}" \
      > "${FIGURES_DIR}/ecdf-multi-epoch-${short_name}-gemma-${pref_code}.png"

    "${SCRIPT_DIR}/scripts/plot-violin-multi-epoch.py" \
      "${tsv_files[@]}" \
      --scorer "${scorer}" \
      --epochs "0,9,18,36,72,144" \
      --title "${title}" \
      > "${FIGURES_DIR}/violin-multi-epoch-${short_name}-gemma-${pref_code}.png"
  done
done

multi_epoch_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "ecdf-multi-epoch-*.png" -type f | wc -l || true)
echo ""
echo "* Generated ${multi_epoch_count} multi-epoch ECDF plots (18 expected: 6 groups x 3 preferences) in ${FIGURES_DIR}/"

plot_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "ecdf-*.png" -type f | wc -l || true)
echo ""
echo "* Generated ${plot_count} ECDF plots (54 T=0 vs T=144 + 18 multi-epoch = 72 total expected) in ${FIGURES_DIR}/"
echo ""
echo "#########################################################################"
echo ""
echo "* Step 6.0: Validating multimodal Gemma scores against text-only..."
echo ""

if [[ -f "${POSTS_0_144_TSV}" ]]; then
  echo "  Generating image-URL list from ${POSTS_0_144_TSV##*/}..."

  "${SCRIPT_DIR}/scripts/filter-posts-with-images.py" \
    < "${POSTS_0_144_TSV}" \
    > "${IMAGE_URIS_TSV}"

  img_count=$(wc -l < "${IMAGE_URIS_TSV}" || true)
  echo "  ${img_count} of $(wc -l < "${POSTS_0_144_TSV}" || true) posts carry >=1 image"

  echo "  Checking media-free posts score identically across pipelines (non-blocking)..."

  "${SCRIPT_DIR}/scripts/assert-gemma-multimodal-matches-textonly.py" \
    --posts "${POSTS_0_144_TSV}" \
    --images "${IMAGE_URIS_TSV}" \
    --textonly-dir "${RAW_FULL_GEMMA_DIR}" \
    --mm-dir "${RAW_FULL_GEMMA_MM_DIR}" || true
else
  echo "  Skipping multimodal validation: ${POSTS_0_144_TSV} not found"
fi

echo ""
echo "#########################################################################"
echo ""
echo "* Step 6.1: Plotting score correlations between models..."
echo ""

declare -a comparisons=(
  "haiku:opus:Haiku:Opus"
  "haiku:gemma:Haiku:Gemma"
  "haiku:gemma-mm:Haiku:Gemma (MM)"
  "opus:gemma:Opus:Gemma"
  "opus:gemma-mm:Opus:Gemma (MM)"
  "gemma:gemma-mm:Gemma:Gemma (MM)"
)
declare -a preferences=("8" "a" "f")
declare -A pref_labels=(
  ["8"]="P8"
  ["a"]="P10"
  ["f"]="P15"
)

for comparison in "${comparisons[@]}"; do
  IFS=':' read -r model_a model_b label_a label_b <<< "${comparison}"

  if [[ "${model_a}" == "haiku" ]]; then
    scores_a_dir="${RAW_FULL_HAIKU_DIR}"
  elif [[ "${model_a}" == "opus" ]]; then
    scores_a_dir="${RAW_FULL_OPUS_DIR}"
  elif [[ "${model_a}" == "gemma" ]]; then
    scores_a_dir="${RAW_FULL_GEMMA_DIR}"
  elif [[ "${model_a}" == "gemma-mm" ]]; then
    scores_a_dir="${RAW_FULL_GEMMA_MM_DIR}"
  else
    echo "  Error: Unknown model_a '${model_a}'"
    continue
  fi

  if [[ "${model_b}" == "haiku" ]]; then
    scores_b_dir="${RAW_FULL_HAIKU_DIR}"
  elif [[ "${model_b}" == "opus" ]]; then
    scores_b_dir="${RAW_FULL_OPUS_DIR}"
  elif [[ "${model_b}" == "gemma" ]]; then
    scores_b_dir="${RAW_FULL_GEMMA_DIR}"
  elif [[ "${model_b}" == "gemma-mm" ]]; then
    scores_b_dir="${RAW_FULL_GEMMA_MM_DIR}"
  else
    echo "  Error: Unknown model_b '${model_b}'"
    continue
  fi

  for pref in "${preferences[@]}"; do
    pref_label="${pref_labels[${pref}]}"
    scores_a="${scores_a_dir}/scores-${pref}-${model_a}.jsonl"
    scores_b="${scores_b_dir}/scores-${pref}-${model_b}.jsonl"

    if [[ ! -f "${scores_a}" ]]; then
      echo "  Skipping ${label_a} vs ${label_b} for ${pref_label}: ${scores_a} not found"
      continue
    fi
    if [[ ! -f "${scores_b}" ]]; then
      echo "  Skipping ${label_a} vs ${label_b} for ${pref_label}: ${scores_b} not found"
      continue
    fi

    echo "  Plotting ${label_a} vs ${label_b} for ${pref_label}..."
    "${SCRIPT_DIR}/scripts/plot-score-correlation.py" \
      "${scores_a}" \
      "${scores_b}" \
      --model-a "${label_a}" \
      --model-b "${label_b}" \
      --preference "${pref_label}" \
      > "${FIGURES_DIR}/correlation-${model_a}-${model_b}-${pref}.png"
  done
done

echo ""
echo "* Step 6.2: Plotting score correlations between humans and models..."
echo ""

declare -a human_comparisons=(
  "haiku:Haiku 4.5"
  "opus:Opus 4.7"
  "gemma:Gemma 4"
  "gemma-mm:Gemma 4 (MM)"
)

declare -a humans=(
  "hychou:${HYCHOU_SCORES}:Annotater H"
  "jinyu:${JINYU_SCORES}:Annotater J"
)

for name_path in "${humans[@]}"; do
  IFS=':' read -r human_name path_to_scores annotater_code <<< "${name_path}"

  if [[ ! -f "${path_to_scores}" ]]; then
    echo "  Skipping ${human_name} vs. LLM plots: ${path_to_scores} not found"
    continue
  fi

  echo "  Generating ${human_name} vs. LLM correlation plots (9)..."
  for comparison in "${human_comparisons[@]}"; do
    IFS=':' read -r model label <<< "${comparison}"

    if [[ "${model}" == "haiku" ]]; then
      scores_dir="${RAW_FULL_HAIKU_DIR}"
    elif [[ "${model}" == "opus" ]]; then
      scores_dir="${RAW_FULL_OPUS_DIR}"
    elif [[ "${model}" == "gemma" ]]; then
      scores_dir="${RAW_FULL_GEMMA_DIR}"
    elif [[ "${model}" == "gemma-mm" ]]; then
      scores_dir="${RAW_FULL_GEMMA_MM_DIR}"
    fi

    for pref in "${preferences[@]}"; do
      pref_label="${pref_labels[${pref}]}"
      llm_scores="${scores_dir}/scores-${pref}-${model}.jsonl"

      if [[ ! -f "${llm_scores}" ]]; then
        echo "  Skipping ${human_name} vs ${label} for ${pref_label}: ${llm_scores} not found"
        continue
      fi

      echo "  Plotting ${human_name} vs ${label} for ${pref_label}..."
      "${SCRIPT_DIR}/scripts/plot-human-llm-correlation.py" \
        "${path_to_scores}" \
        "${llm_scores}" \
        --preference "${pref}" \
        --model "${label}" \
        --annotater-code "${annotater_code}" \
        > "${FIGURES_DIR}/correlation-${human_name}-${model}-${pref}.png"
    done
  done
done

echo ""
echo "* Step 6.3: Plotting score correlations between humans..."
echo ""

if [[ -f "${HYCHOU_SCORES}" ]] && [[ -f "${JINYU_SCORES}" ]]; then
  echo "  Generating inter-human correlation plots (4: 3 preferences + overall)..."

  for pref in "${preferences[@]}"; do
    pref_label="${pref_labels[${pref}]}"
    echo "  Plotting hychou vs jinyu for ${pref_label}..."
    "${SCRIPT_DIR}/scripts/plot-inter-human-correlation.py" \
      "${HYCHOU_SCORES}" \
      "${JINYU_SCORES}" \
      --preference "${pref}" \
      --annotater-code-x "Annotater H" \
      --annotater-code-y "Annotater J" \
      > "${FIGURES_DIR}/correlation-hychou-jinyu-${pref}.png"
  done

  echo "  Plotting hychou vs jinyu overall..."
  "${SCRIPT_DIR}/scripts/plot-inter-human-correlation.py" \
    "${HYCHOU_SCORES}" \
    "${JINYU_SCORES}" \
    --annotater-code-x "Annotater H" \
    --annotater-code-y "Annotater J" \
    > "${FIGURES_DIR}/correlation-hychou-jinyu.png"
else
  echo "  Skipping inter-human plots: hychou or jinyu scores not found"
fi

correlation_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "correlation-*.png" -type f | wc -l || true)
echo ""
echo "* Generated ${correlation_count} correlation plots (18 expected: 3 model-pairs + 3 human-vs-LLM x 3 preferences) in ${FIGURES_DIR}/"
echo ""
echo "#########################################################################"
echo ""
echo "* Step 7: Plotting alignment scores by feedContext..."
echo ""

declare -a models=("haiku" "opus" "gemma")
declare -A model_labels=(
  ["haiku"]="Haiku"
  ["opus"]="Opus"
  ["gemma"]="Gemma"
)
declare -a preferences=("8" "a" "f")
declare -A pref_labels=(
  ["8"]="P8"
  ["a"]="P10"
  ["f"]="P15"
)

for pref in "${preferences[@]}"; do
  pref_label="${pref_labels[${pref}]}"

  for model in "${models[@]}"; do
    model_label="${model_labels[${model}]}"
    scorer="${model}${pref}"

    mapfile -t tsv_files < <(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf-opus8-opusa-opusf-gemma8-gemmaa-gemmaf_bot-${pref}-*.tsv" -type f | sort || true)

    if [[ ${#tsv_files[@]} -eq 0 ]]; then
      echo "  Skipping Group ${pref} (${model_label}): no matching files found"
      continue
    fi

    echo "  Plotting Group ${pref} by feedContext (${model_label}, ${#tsv_files[@]} files)..."
    "${SCRIPT_DIR}/scripts/plot-violin-by-feedcontext.py" \
      "${tsv_files[@]}" \
      --scorer "${scorer}" \
      --title "Group ${pref} Alignment by feedContext (${model_label}), ${pref_label}" \
      > "${FIGURES_DIR}/feedcontext-${pref}-${model}.png"
  done
done

feedcontext_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "feedcontext-*.png" -type f | wc -l || true)
echo ""
echo "* Generated ${feedcontext_count} feedContext plots (9 expected: 3 preferences x 3 models) in ${FIGURES_DIR}/"
echo ""
echo "#########################################################################"
echo ""
echo "* Step 8: Plotting full-feed alignment by signal type (T=0 vs T=N)..."
echo ""

BY_SIGNAL_SCRIPT="${SCRIPT_DIR}/scripts/plot-violin-by-signal.py"

declare -A by_signal_pref_label=(
  ["8"]="Group 8"
  ["a"]="Group 10"
  ["f"]="Group 15"
)
declare -A by_signal_haiku_scorer=(["8"]="haiku8" ["a"]="haikua" ["f"]="haikuf")
declare -A by_signal_opus_scorer=(["8"]="opus8"   ["a"]="opusa"  ["f"]="opusf")
declare -A by_signal_gemma_scorer=(["8"]="gemma8" ["a"]="gemmaa" ["f"]="gemmaf")
declare -a by_signal_signals=("rM" "iL" "iR" "iC" "iQ" "iX")
declare -a by_signal_gemma_epoch_pairs=("0,9" "0,18" "0,36" "0,72" "0,144")

build_by_signal_args() {
  local pref="$1"
  by_signal_args=()
  local sig
  for sig in "${by_signal_signals[@]}"; do
    local files=()
    mapfile -t files < <(find "${INTERIM_DIR}" -maxdepth 1 \
      -name "epoch-timestamp-reqId-feedContext-uri-haiku8-haikua-haikuf-opus8-opusa-opusf-gemma8-gemmaa-gemmaf_bot-${pref}-${sig}-*.tsv" \
      -type f | sort || true)
    if [[ ${#files[@]} -eq 0 ]]; then
      echo "  Warning: no files for pref=${pref} signal=${sig}, skipping" >&2
      continue
    fi
    by_signal_args+=("--signal" "${sig}" "--files" "${files[@]}")
  done
}

echo "  Haiku 4.5: T=0 vs T=144..."
for pref in "8" "a" "f"; do
  build_by_signal_args "${pref}"

  "${BY_SIGNAL_SCRIPT}" \
    --scorer "${by_signal_haiku_scorer[${pref}]}" \
    --epochs "0,144" \
    --title "${by_signal_pref_label[${pref}]} (Haiku 4.5)" \
    "${by_signal_args[@]}" \
    > "${FIGURES_DIR}/violin-by-signal-${pref}-haiku-0-144.png"
done

echo "  Opus 4.7: T=0 vs T=144..."
for pref in "8" "a" "f"; do
  build_by_signal_args "${pref}"

  "${BY_SIGNAL_SCRIPT}" \
    --scorer "${by_signal_opus_scorer[${pref}]}" \
    --epochs "0,144" \
    --title "${by_signal_pref_label[${pref}]} (Opus 4.7)" \
    "${by_signal_args[@]}" \
    > "${FIGURES_DIR}/violin-by-signal-${pref}-opus-0-144.png"
done

echo "  Gemma 4: epoch pairs..."
for pref in "8" "a" "f"; do
  build_by_signal_args "${pref}"

  for epoch_pair in "${by_signal_gemma_epoch_pairs[@]}"; do
    e0="${epoch_pair%%,*}"
    e1="${epoch_pair##*,}"
    "${BY_SIGNAL_SCRIPT}" \
      --scorer "${by_signal_gemma_scorer[${pref}]}" \
      --epochs "${epoch_pair}" \
      --title "${by_signal_pref_label[${pref}]} (Gemma 4)" \
      "${by_signal_args[@]}" \
      > "${FIGURES_DIR}/violin-by-signal-${pref}-gemma-${e0}-${e1}.png"
  done
done

by_signal_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "violin-by-signal-*.png" -type f | wc -l || true)
echo ""
echo "* Generated ${by_signal_count} by-signal violin plots (21 expected: 3 Haiku + 3 Opus + 15 Gemma) in ${FIGURES_DIR}/"
echo ""
echo "#########################################################################"
echo ""

cat <<SUMMARY
---------------------------------------
       Processing Complete
---------------------------------------
SUMMARY
