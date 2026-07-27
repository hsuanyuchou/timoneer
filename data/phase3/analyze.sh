#!/bin/bash
#
# Usage: ./analyze.sh

set -e                    # Exit on error
shopt -s inherit_errexit  # Inherit set -e in command substitutions

################################################################################

PARALLEL_JOBS=8

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW_DIR="${SCRIPT_DIR}/0-raw"
FIGURES_DIR="${SCRIPT_DIR}/3-figures"

mkdir -p "${FIGURES_DIR}"

echo "#########################################################################"
echo "                            Phase 3 Analysis"
echo "#########################################################################"
echo ""
echo "* Step 1: Plotting inter-rater agreement (overall and per preference)..."
echo ""

PREF_CODES=(E0 E8 Ea Ef P0b P0e P1b P1e P2b P2e P3b P3e)

LLM_CACHE_DIR="${RAW_DIR}/cache"
LLM_OUTGROUP_CACHE_DIR="${RAW_DIR}/../0-raw-out-group/cache-outgroup"

SAMPLED_URIS="${RAW_DIR}/../../annotate-phase3/epoch72-12prefs-uris.tsv"
HYCHOU_ANNOTATIONS="${RAW_DIR}/../0-raw-hychou/annotations-hychou-raw.jsonl"
JINYU_ANNOTATIONS="${RAW_DIR}/../0-raw-jinyu/annotations-jinyu.jsonl"
LLM_SAMPLED_HAIKU_CACHE_DIR="${RAW_DIR}/../0-raw-sampled-haiku/cache-sampled-haiku"

SCALE_FLAGS=("" "--3x3" "--2x2")
SCALE_SUFFIXES=("" "-3x3" "-2x2")
SCALE_NAMES=("7x7" "3x3" "2x2")

run_human_llm_agreement() {
  local human_annotations="$1" human_label="$2" human_name="$3"
  local llm_cache="$4" llm_outgroup="$5" llm_label="$6" llm_name="$7" prefcode="$8"
  local prefcode_suffix="" prefcode_arg=() prefcode_desc=""
  if [[ -n "${prefcode}" ]]; then
    prefcode_suffix="-${prefcode}"
    prefcode_arg=(--prefcode "${prefcode}")
    prefcode_desc=" for ${prefcode}"
  fi

  local i
  for i in "${!SCALE_FLAGS[@]}"; do
    local flag_arg=()
    [[ -n "${SCALE_FLAGS[${i}]}" ]] && flag_arg=("${SCALE_FLAGS[${i}]}")

    echo "  Plotting ${human_name} vs. ${llm_label} agreement${prefcode_desc} (${SCALE_NAMES[${i}]})..."

    "${SCRIPT_DIR}/scripts/plot-human-llm-agreement.py" \
      "${human_annotations}" \
      "${llm_cache}" \
      "${llm_outgroup}" \
      "${prefcode_arg[@]}" \
      --label-human "${human_label}" \
      --label-llm "${llm_label}" \
      "${flag_arg[@]}" \
      > "${FIGURES_DIR}/agreement-${human_name}-${llm_name}${prefcode_suffix}${SCALE_SUFFIXES[${i}]}.png"
  done
}

run_human_human_agreement() {
  local prefcode="$1"
  local prefcode_suffix="" prefcode_arg=() prefcode_desc=""
  if [[ -n "${prefcode}" ]]; then
    prefcode_suffix="-${prefcode}"
    prefcode_arg=(--prefcode "${prefcode}")
    prefcode_desc=" for ${prefcode}"
  fi

  local i
  for i in "${!SCALE_FLAGS[@]}"; do
    local flag_arg=()
    [[ -n "${SCALE_FLAGS[${i}]}" ]] && flag_arg=("${SCALE_FLAGS[${i}]}")

    echo "  Plotting hychou vs. jinyu agreement${prefcode_desc} (${SCALE_NAMES[${i}]})..."

    "${SCRIPT_DIR}/scripts/plot-human-human-agreement.py" \
      "${HYCHOU_ANNOTATIONS}" \
      "${JINYU_ANNOTATIONS}" \
      "${prefcode_arg[@]}" \
      --label-x "Annotator H" \
      --label-y "Annotator J" \
      "${flag_arg[@]}" \
      > "${FIGURES_DIR}/agreement-hychou-jinyu${prefcode_suffix}${SCALE_SUFFIXES[${i}]}.png"
  done
}

for human_annotations_name_label in \
  "${HYCHOU_ANNOTATIONS}:hychou:Annotator H" \
  "${JINYU_ANNOTATIONS}:jinyu:Annotator J"; do
  IFS=":" read -r human_annotations human_name human_label <<< "${human_annotations_name_label}"

  run_human_llm_agreement "${human_annotations}" "${human_label}" "${human_name}" \
    "${LLM_CACHE_DIR}" "${LLM_OUTGROUP_CACHE_DIR}" "Gemma" "gemma" ""
  run_human_llm_agreement "${human_annotations}" "${human_label}" "${human_name}" \
    "${LLM_SAMPLED_HAIKU_CACHE_DIR}" "${LLM_SAMPLED_HAIKU_CACHE_DIR}" "Haiku" "haiku" ""

  for prefcode in "${PREF_CODES[@]}"; do
    run_human_llm_agreement "${human_annotations}" "${human_label}" "${human_name}" \
      "${LLM_CACHE_DIR}" "${LLM_OUTGROUP_CACHE_DIR}" "Gemma" "gemma" "${prefcode}"
    run_human_llm_agreement "${human_annotations}" "${human_label}" "${human_name}" \
      "${LLM_SAMPLED_HAIKU_CACHE_DIR}" "${LLM_SAMPLED_HAIKU_CACHE_DIR}" "Haiku" "haiku" "${prefcode}"
  done
done

run_human_human_agreement ""
for prefcode in "${PREF_CODES[@]}"; do
  run_human_human_agreement "${prefcode}"
done

hychou_agreement_plot_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "agreement-hychou-*.png" -type f | wc -l || true)
(( hychou_agreement_plot_count == 78 + 39 )) || {
  echo "ERROR: expected $((78 + 39)) hychou-* agreement plots, got ${hychou_agreement_plot_count}";
  exit 1;
}

jinyu_agreement_plot_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "agreement-jinyu-*.png" -type f | wc -l || true)
(( jinyu_agreement_plot_count == 78 )) || {
  echo "ERROR: expected 78 jinyu-* agreement plots, got ${jinyu_agreement_plot_count}";
  exit 1;
}

echo ""

run_gemma_haiku_agreement() {
  local prefcode="$1"
  local prefcode_suffix="" prefcode_arg=() prefcode_desc=""
  if [[ -n "${prefcode}" ]]; then
    prefcode_suffix="-${prefcode}"
    prefcode_arg=(--prefcode "${prefcode}")
    prefcode_desc=" for ${prefcode}"
  fi

  local i
  for i in "${!SCALE_FLAGS[@]}"; do
    local flag_arg=()
    [[ -n "${SCALE_FLAGS[${i}]}" ]] && flag_arg=("${SCALE_FLAGS[${i}]}")

    echo "  Plotting Gemma vs. Haiku agreement${prefcode_desc} (${SCALE_NAMES[${i}]})..."

    "${SCRIPT_DIR}/scripts/plot-gemma-haiku-agreement.py" \
      "${SAMPLED_URIS}" \
      "${LLM_CACHE_DIR}" \
      "${LLM_OUTGROUP_CACHE_DIR}" \
      "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
      "${prefcode_arg[@]}" \
      "${flag_arg[@]}" \
      > "${FIGURES_DIR}/agreement-gemma-haiku${prefcode_suffix}${SCALE_SUFFIXES[${i}]}.png"
  done
}

run_gemma_haiku_agreement ""

for prefcode in "${PREF_CODES[@]}"; do
  run_gemma_haiku_agreement "${prefcode}"
done

gemma_haiku_plot_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "agreement-gemma-haiku*.png" -type f | wc -l || true)
(( gemma_haiku_plot_count == 39 )) || {
  echo "ERROR: expected 39 plots, got ${gemma_haiku_plot_count}";
  exit 1;
}

echo ""
echo "#########################################################################"
echo ""
echo "* Step 2: Plotting ratings of signaled posts over time per account..."
echo ""

plot_one() {
  local f="$1"
  local filename identifier

  filename="$(basename "${f}")"
  identifier="${filename#interactions-}"
  identifier="${identifier%.taipei.hsuanyuchou.net.jsonl}"
  identifier="${identifier%.jsonl}"

  if [[ "${identifier}" == bot3-0-0-* ]]; then
    echo "  Skipping ${identifier} (no interactions)..."
    return 0
  fi

  if [[ "${identifier}" == bot3-0-rM-* ]]; then
    echo "  Skipping ${identifier} (not supported yet)..."
    return 0
  fi

  echo "  Plotting ${identifier}..."

  "${SCRIPT_DIR}/scripts/plot-signaled-posts-ratings-over-time-per-account.py" \
    "${f}" \
    > "${FIGURES_DIR}/signaled-posts-ratings-over-time-${identifier}.png"
}
export -f plot_one
export SCRIPT_DIR FIGURES_DIR

{ find "${RAW_DIR}" -maxdepth 1 -name "interactions-bot3-*.jsonl" -type f -print0 || true; } \
  | { sort --zero-terminated || true; } \
  | xargs -0 -P "${PARALLEL_JOBS}" -I {} bash -c "plot_one \"\${1}\"" -- {}

plot_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "signaled-posts-ratings-over-time-*.png" -type f | wc -l || true)
(( plot_count == 720 )) || {
  echo "ERROR: expected 720 plots, got ${plot_count}";
  exit 1;
}

echo ""
echo "#########################################################################"
echo ""
echo "* Step 3: Plotting full feed ratings (stacked area) per account..."
echo ""

plot_stacked_area_one() {
  local f="$1"
  local filename identifier

  filename="$(basename "${f}")"
  identifier="${filename#feeds-}"
  identifier="${identifier%.jsonl}"
  identifier="${identifier%.taipei.hsuanyuchou.net}"

  if [[ "${identifier}" == public || "${identifier}" == bot3-0-* ]]; then
    for prefcode in E0 E8 Ea Ef P0b P0e P1b P1e P2b P2e P3b P3e; do
      echo "  Plotting ${identifier} (Gemma, ${prefcode})..."

      "${SCRIPT_DIR}/scripts/plot-full-feed-ratings-stacked-area-per-account.py" \
        "${f}" \
        --prefcode "${prefcode}" \
        --n-epoch 361 \
        > "${FIGURES_DIR}/full-feed-ratings-stacked-area-${identifier}-gemma-${prefcode}.png"
    done
  elif [[ "${identifier}" == bot3-* ]]; then
    echo "  Plotting ${identifier}..."

    "${SCRIPT_DIR}/scripts/plot-full-feed-ratings-stacked-area-per-account.py" \
      "${f}" \
        --n-epoch 361 \
      > "${FIGURES_DIR}/full-feed-ratings-stacked-area-${identifier}.png"
  fi
}
export -f plot_stacked_area_one
export SCRIPT_DIR FIGURES_DIR

{ find "${RAW_DIR}" -maxdepth 1 -name "feeds-*.jsonl" -type f -print0 || true; } \
  | { sort --zero-terminated || true; } \
  | xargs -0 -P "${PARALLEL_JOBS}" -I {} bash -c "plot_stacked_area_one \"\${1}\"" -- {}

stacked_area_plot_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "full-feed-ratings-stacked-area-*.png" -type f | wc -l || true)
(( stacked_area_plot_count == 804 )) || {
  echo "ERROR: expected 804 plots, got ${stacked_area_plot_count}";
  exit 1;
}
