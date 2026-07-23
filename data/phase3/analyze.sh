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
HUMAN_ANNOTATIONS="${RAW_DIR}/../0-raw-hychou/annotations-hychou-raw.jsonl"
LLM_SAMPLED_HAIKU_CACHE_DIR="${RAW_DIR}/../0-raw-sampled-haiku/cache-sampled-haiku"

echo "  Plotting hychou vs. Gemma agreement..."

"${SCRIPT_DIR}/scripts/plot-human-llm-agreement.py" \
  "${HUMAN_ANNOTATIONS}" \
  "${LLM_CACHE_DIR}" \
  "${LLM_OUTGROUP_CACHE_DIR}" \
  --label-human "Annotator H" \
  --label-llm "Gemma" \
  > "${FIGURES_DIR}/agreement-hychou-gemma.png"

echo "  Plotting hychou vs. Gemma agreement (3x3)..."

"${SCRIPT_DIR}/scripts/plot-human-llm-agreement.py" \
  "${HUMAN_ANNOTATIONS}" \
  "${LLM_CACHE_DIR}" \
  "${LLM_OUTGROUP_CACHE_DIR}" \
  --label-human "Annotator H" \
  --label-llm "Gemma" \
  --3x3 \
  > "${FIGURES_DIR}/agreement-hychou-gemma-3x3.png"

echo "  Plotting hychou vs. Haiku agreement..."

"${SCRIPT_DIR}/scripts/plot-human-llm-agreement.py" \
  "${HUMAN_ANNOTATIONS}" \
  "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
  "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
  --label-human "Annotator H" \
  --label-llm "Haiku" \
  > "${FIGURES_DIR}/agreement-hychou-haiku.png"

echo "  Plotting hychou vs. Haiku agreement (3x3)..."

"${SCRIPT_DIR}/scripts/plot-human-llm-agreement.py" \
  "${HUMAN_ANNOTATIONS}" \
  "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
  "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
  --label-human "Annotator H" \
  --label-llm "Haiku" \
  --3x3 \
  > "${FIGURES_DIR}/agreement-hychou-haiku-3x3.png"

for prefcode in "${PREF_CODES[@]}"; do
  echo "  Plotting hychou vs. Gemma agreement for ${prefcode}..."

  "${SCRIPT_DIR}/scripts/plot-human-llm-agreement.py" \
    "${HUMAN_ANNOTATIONS}" \
    "${LLM_CACHE_DIR}" \
    "${LLM_OUTGROUP_CACHE_DIR}" \
    --prefcode "${prefcode}" \
    --label-human "Annotator H" \
    --label-llm "Gemma" \
    > "${FIGURES_DIR}/agreement-hychou-gemma-${prefcode}.png"

  echo "  Plotting hychou vs. Gemma agreement for ${prefcode} (3x3)..."

  "${SCRIPT_DIR}/scripts/plot-human-llm-agreement.py" \
    "${HUMAN_ANNOTATIONS}" \
    "${LLM_CACHE_DIR}" \
    "${LLM_OUTGROUP_CACHE_DIR}" \
    --prefcode "${prefcode}" \
    --label-human "Annotator H" \
    --label-llm "Gemma" \
    --3x3 \
    > "${FIGURES_DIR}/agreement-hychou-gemma-${prefcode}-3x3.png"

  echo "  Plotting hychou vs. Haiku agreement for ${prefcode}..."

  "${SCRIPT_DIR}/scripts/plot-human-llm-agreement.py" \
    "${HUMAN_ANNOTATIONS}" \
    "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
    "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
    --prefcode "${prefcode}" \
    --label-human "Annotator H" \
    --label-llm "Haiku" \
    > "${FIGURES_DIR}/agreement-hychou-haiku-${prefcode}.png"

  echo "  Plotting hychou vs. Haiku agreement for ${prefcode} (3x3)..."

  "${SCRIPT_DIR}/scripts/plot-human-llm-agreement.py" \
    "${HUMAN_ANNOTATIONS}" \
    "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
    "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
    --prefcode "${prefcode}" \
    --label-human "Annotator H" \
    --label-llm "Haiku" \
    --3x3 \
    > "${FIGURES_DIR}/agreement-hychou-haiku-${prefcode}-3x3.png"
done

agreement_plot_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "agreement-hychou-*.png" -type f | wc -l || true)
(( agreement_plot_count == 52 )) || {
  echo "ERROR: expected 52 plots, got ${agreement_plot_count}";
  exit 1;
}

echo ""
echo "  Plotting Gemma vs. Haiku agreement..."

"${SCRIPT_DIR}/scripts/plot-gemma-haiku-agreement.py" \
  "${SAMPLED_URIS}" \
  "${LLM_CACHE_DIR}" \
  "${LLM_OUTGROUP_CACHE_DIR}" \
  "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
  > "${FIGURES_DIR}/agreement-gemma-haiku.png"

echo "  Plotting Gemma vs. Haiku agreement (3x3)..."

"${SCRIPT_DIR}/scripts/plot-gemma-haiku-agreement.py" \
  "${SAMPLED_URIS}" \
  "${LLM_CACHE_DIR}" \
  "${LLM_OUTGROUP_CACHE_DIR}" \
  "${LLM_SAMPLED_HAIKU_CACHE_DIR}" \
  --3x3 \
  > "${FIGURES_DIR}/agreement-gemma-haiku-3x3.png"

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
