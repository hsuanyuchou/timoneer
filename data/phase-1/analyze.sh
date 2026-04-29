#!/bin/bash
# Phase 1 Data Processing Pipeline
# Complete pipeline: Raw JSONL -> Interim TSV -> ANOSIM Analysis
#
# Steps:
#   1. Extract feedContext distributions (0-raw/ -> 1-interim/)
#   2. Analyze post reappearance (DV2)
#   3. Find first feedContext occurrences
#   4. Run composition tests (ANOSIM + PERMANOVA) (DV1)
#
# Usage: ./analyze.sh

set -e  # Exit on error
shopt -s inherit_errexit  # Inherit set -e in command substitutions

################################################################################

# Configuration
KEEP_AFTER="2026-04-17T04:11Z"   # Keep feeds after this timestamp
KEEP_BEFORE="2026-04-24T04:14Z"  # Keep feeds before this timestamp
PERMUTATIONS=9999                # Use 9999 for publication quality
# PERMUTATIONS=1                   # Use 1 for testing (faster)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW_DIR="${SCRIPT_DIR}/0-raw"
INTERIM_DIR="${SCRIPT_DIR}/1-interim"
PROCESSED_DIR="${SCRIPT_DIR}/2-processed"
FIGURES_DIR="${SCRIPT_DIR}/figures"

# Create directories if they don't exist
mkdir -p "${INTERIM_DIR}"
mkdir -p "${PROCESSED_DIR}"
mkdir -p "${FIGURES_DIR}"

# Verify synchronized start using Python script
if ! "${SCRIPT_DIR}/scripts/validate-bot-sync.py" "${RAW_DIR}"; then
  echo "ERROR: Cannot proceed with unsynchronized bots"
  exit 1
fi

cat <<HEADER
---------------------------------------
    Phase 1 Data Processing
---------------------------------------
Raw data:       ${RAW_DIR}
Interim data:   ${INTERIM_DIR}
Processed data: ${PROCESSED_DIR}
Figures:        ${FIGURES_DIR}
Time range:     ${KEEP_AFTER} to ${KEEP_BEFORE}

HEADER

################################################################################

echo "* Step 0: Clipping raw data to timestamp range..."

if ! "${SCRIPT_DIR}/scripts/clip-raw-feeds.py" \
  "${RAW_DIR}" \
  "${INTERIM_DIR}" \
  "${KEEP_AFTER}" \
  "${KEEP_BEFORE}"; then
  echo "ERROR: Failed to clip raw feed data"
  exit 1
fi

if ! "${SCRIPT_DIR}/scripts/clip-raw-interactions.py" \
  "${RAW_DIR}" \
  "${INTERIM_DIR}" \
  "${KEEP_AFTER}" \
  "${KEEP_BEFORE}"; then
  echo "ERROR: Failed to clip raw interaction data"
  exit 1
fi

################################################################################

echo "* Step 1: Extracting feedContext distributions from clipped feed files..."

for f in "${INTERIM_DIR}"/clipped-feeds-*.jsonl; do
  filename="$(basename "${f}")"
  echo "  Processing ${filename}..."
  identifier="${filename#clipped-feeds-}"
  identifier="${identifier%.jsonl}"
  output_name="timestamp-uri-feedContext_${identifier}.tsv"
  "${SCRIPT_DIR}/scripts/extract-feed-contexts.py" "${f}" > "${INTERIM_DIR}/${output_name}"
done

tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "timestamp-uri-feedContext_*.tsv" -type f | wc -l || true)
echo "* Generated ${tsv_count} TSV files"
echo ""

################################################################################

echo "* Step 2: Analyzing post reappearance..."

# Array of all signal codes (including control '0')
SIGNALS=(0 rL rM cI cA cR cE iS iL iR iC iQ iX)

for signal in "${SIGNALS[@]}"; do
  for replica in {0..4}; do
    feed_file="${INTERIM_DIR}/clipped-feeds-bot-${signal}-${replica}.taipei.hsuanyuchou.net.jsonl"
    interaction_file="${INTERIM_DIR}/clipped-interactions-bot-${signal}-${replica}.taipei.hsuanyuchou.net.jsonl"

    if [[ -f "${feed_file}" && -f "${interaction_file}" ]]; then
      echo "  Checking bot-${signal}-${replica}..."
      "${SCRIPT_DIR}/scripts/analyze-post-reappearance.py" \
        "${feed_file}" \
        "${interaction_file}" \
        > "${PROCESSED_DIR}/reappearance-bot-${signal}-${replica}.txt"
    fi
  done
done

reappearance_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "reappearance-*.txt" -type f | wc -l || true)
echo "* Generated ${reappearance_count} reappearance reports"
echo ""

################################################################################

echo "* Step 3: Analyzing feedContext first occurrences (temporal analysis)..."

for signal in "${SIGNALS[@]}"; do
  for replica in {0..4}; do
    tsv_file="${INTERIM_DIR}/timestamp-uri-feedContext_bot-${signal}-${replica}.taipei.hsuanyuchou.net.tsv"

    if [[ -f "${tsv_file}" ]]; then
      echo "  Analyzing bot-${signal}-${replica}..."
      "${SCRIPT_DIR}/scripts/extract-first-occurrences.py" "${tsv_file}" \
        > "${PROCESSED_DIR}/first-occurrence-bot-${signal}-${replica}.txt"
    fi
  done
done

public_tsv="${INTERIM_DIR}/timestamp-uri-feedContext_public.tsv"
if [[ -f "${public_tsv}" ]]; then
  echo "  Analyzing public feed..."
  "${SCRIPT_DIR}/scripts/extract-first-occurrences.py" "${public_tsv}" \
    > "${PROCESSED_DIR}/first-occurrence-public.txt"
fi

occurrence_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "first-occurrence-*.txt" -type f | wc -l || true)
echo "* Generated ${occurrence_count} first-occurrence reports"
echo ""

################################################################################

echo "* Step 4: Running composition tests..."
echo ""

echo "* Step 4a: Running temporal snapshot tests (ANOSIM + PERMANOVA at each timepoint)..."
"${SCRIPT_DIR}/scripts/analyze-composition-snapshot.py" \
  --permutations "${PERMUTATIONS}"
echo ""

echo "* Step 4b: Running temporal cumulative tests (ANOSIM + PERMANOVA from T=0 to T)..."
"${SCRIPT_DIR}/scripts/analyze-composition-cumulative.py" \
  --permutations "${PERMUTATIONS}"
echo ""

composition_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "composition-*.tsv" -type f | wc -l || true)
echo "* Generated ${composition_count} composition test result files (ANOSIM + PERMANOVA)"
echo ""

################################################################################

echo "* Step 5: Calculating time to first feedContext..."
echo ""

echo "* Step 5a: Generating time measurements for individual bots..."
for signal in rL rM cI cA cR cE iS iL iR iC iQ iX; do
  for replica in {0..4}; do
    handle="bot-${signal}-${replica}.taipei.hsuanyuchou.net"
    echo "  Processing ${handle}..."
    "${SCRIPT_DIR}/scripts/count-time-before-first-feedContext-category-appears.py" "${handle}"
  done
done

time_individual_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "time-before-first-feedContext-category_bot-*.tsv" -type f | wc -l || true)
echo "* Generated ${time_individual_count} individual time measurement files"
echo ""

echo "* Step 5b: Aggregating time measurements by signal group..."
for signal in rL rM cI cA cR cE iS iL iR iC iQ iX; do
  echo "  Aggregating signal: ${signal}..."
  "${SCRIPT_DIR}/scripts/aggregate-time-before-first-feedContext-category-by-signal-group.py" "${signal}"
done

time_aggregated_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "time-before-first-feedContext-category_signal-*_aggregated.tsv" -type f | wc -l || true)
echo "* Generated ${time_aggregated_count} aggregated time measurement files"
echo ""

################################################################################

echo "* Step 6: Generating composition stack plots..."
echo ""

echo "* Step 6a: Generating per-signal stack plots (all 13 signal types)..."
for signal in 0 rL rM cI cA cR cE iS iL iR iC iQ iX; do
  echo "  Plotting signal: ${signal}..."
  "${SCRIPT_DIR}/scripts/plot-composition-stackplot-per-signal.py" "${signal}"
done

echo ""
echo "* Step 6b: Generating public feed stack plot..."
public_tsv="${INTERIM_DIR}/timestamp-uri-feedContext_public.tsv"
if [[ -f "${public_tsv}" ]]; then
  "${SCRIPT_DIR}/scripts/plot-composition-stackplot-per-bot.py" "${public_tsv}"
fi

stackplot_count=$(find "${FIGURES_DIR}" -maxdepth 1 -name "stackplot-*.png" -type f | wc -l || true)
echo "* Generated ${stackplot_count} stack plots"
echo ""

################################################################################

final_tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "timestamp-uri-feedContext_*.tsv" -type f | wc -l || true)
final_reappearance_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "reappearance-*.txt" -type f | wc -l || true)
final_occurrence_count=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "first-occurrence-*.txt" -type f | wc -l || true)
final_composition_tsv=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "composition-*.tsv" -type f | wc -l || true)
final_anosim_png=$(find "${FIGURES_DIR}" -maxdepth 1 -name "anosim-*.png" -type f | wc -l || true)
final_permanova_png=$(find "${FIGURES_DIR}" -maxdepth 1 -name "permanova-*.png" -type f | wc -l || true)
final_composition_stackplot=$(find "${FIGURES_DIR}" -maxdepth 1 -name "stackplot-*.png" -type f | wc -l || true)
final_time_individual=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "time-before-first-feedContext-category_bot-*.tsv" -type f | wc -l || true)
final_time_aggregated=$(find "${PROCESSED_DIR}" -maxdepth 1 -name "time-before-first-feedContext-category_signal-*_aggregated.tsv" -type f | wc -l || true)

cat <<SUMMARY
---------------------------------------
       Processing Complete
---------------------------------------

Interim data (${INTERIM_DIR}):
  - ${final_tsv_count} TSV files (format: timestamp-uri-feedContext) (66 total: 65 bots + 1 public)

Processed data (${PROCESSED_DIR}):
  - ${final_reappearance_count} reappearance reports (DV2, experimental bots only)
  - ${final_occurrence_count} first-occurrence reports (66 total: all bots + public)
  - ${final_composition_tsv} composition test files (DV1, ANOSIM + PERMANOVA):
      * composition-temporal-snapshot.tsv (tests at each timepoint)
      * composition-temporal-cumulative.tsv (cumulative tests from experiment start)
  - ${final_time_individual} individual time measurement files (wall-clock time to first feedContext)
  - ${final_time_aggregated} aggregated time measurement files (by signal group)

Figures (${FIGURES_DIR}):
  - ${final_anosim_png} ANOSIM R(t) plots
  - ${final_permanova_png} PERMANOVA F(t) plots
  - ${final_composition_stackplot} composition stack plots (proportion-based)

Statistical test configuration:
  - Tests: ANOSIM (rank-based) + PERMANOVA (distance-based)
  - Permutations: ${PERMUTATIONS} per test
  - Random seed: 42 (deterministic, reproducible)
  - Distance metric: Bray-Curtis dissimilarity

All analysis complete! Results ready for publication.
SUMMARY
