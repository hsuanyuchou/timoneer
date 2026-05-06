#!/bin/bash
# Phase 2 Data Analysis Pipeline:
#      Raw JSONL
#   -> Interim TSV
#   -> Processed MD / Figures PNG
#
# Steps:
#   1. Extract (epoch, timestamp, feedContext, uri) from feed-*.jsonl
#   2. Qualitative analysis: feedContext keywords matching preferences
#   3. [TODO] Extract alignment scores (once LLM scoring completes)
#   4. [TODO] Analyze alignment score trajectories
#   5. [TODO] Statistical tests on alignment scores
#   6. [TODO] Generate alignment score plots
#
# Usage: ./analyze.sh

set -e                    # Exit on error
shopt -s inherit_errexit  # Inherit set -e in command substitutions

################################################################################

# Configuration
KEEP_AFTER="2026-04-27T06:48:09.215Z"   # Keep feeds after this timestamp
KEEP_BEFORE="2026-04-28T14:58Z"         # Keep feeds before this timestamp
# Note: PERMUTATIONS will be used in Steps 5-6 when implemented
# PERMUTATIONS=9999                # Use 9999 for publication quality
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
echo "* Step 1: Extracting (epoch, timestamp, feedContext, uri) from feed-*.jsonl..."
echo ""

for f in "${RAW_DIR}"/feed-*.jsonl; do
  if [[ ! -f "${f}" ]]; then
    continue
  fi

  filename="$(basename "${f}")"
  echo "  Processing ${filename}..."

  # Extract identifier from feed-{identifier}.jsonl
  identifier="${filename#feed-}"
  identifier="${identifier%.jsonl}"

  output_name="epoch-timestamp-feedContext-uri_${identifier}.tsv"
  "${SCRIPT_DIR}/scripts/feed-jsonl-to-epoch-timestamp-feedContext-uri.py" "${f}" \
    > "${INTERIM_DIR}/${output_name}"
done

tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-feedContext-uri_*.tsv" -type f | wc -l || true)
echo ""
echo "* Generated ${tsv_count} TSV files"
echo ""
echo ""
echo "#########################################################################"
echo ""
echo "* Step 2: Qualitative analysis - feedContext keyword matching..."
echo ""

# # Extract all unique feedContext values
# echo "  Extracting unique feedContext values from all feeds..."
# cat "${INTERIM_DIR}"/epoch-timestamp-feedContext-uri_*.tsv | \
#   awk -F'\t' '{print $3}' | \
#   sort -u > "${PROCESSED_DIR}/unique-feedContexts.txt" || true

# unique_count=$(wc -l < "${PROCESSED_DIR}/unique-feedContexts.txt" || true)
# echo "  Found ${unique_count} unique feedContext values"
# echo ""

# # Phase 2 preferences (from PHASE2_DESIGN.md):
# # P8 (8): "quantum computing, Machine Learning research, politics with focus on Europe"
# # P10 (a): "music, biking, meditation, architecture"
# # P15 (f): "videogame development" (avoid news, sad, rude, controversial, quote-dunking, politics)
# echo "  Searching for preference-related keywords in feedContext values..."
# echo ""

# echo "  P8 keywords (quantum, machine learning, ML, politics, Europe):"
# grep -iE '(quantum|machine|ml|politic|europe)' "${PROCESSED_DIR}/unique-feedContexts.txt" > "${PROCESSED_DIR}/feedContext-keywords-p8.txt" || true
# p8_matches=$(wc -l < "${PROCESSED_DIR}/feedContext-keywords-p8.txt" || echo "0")
# if [[ ${p8_matches} -gt 0 ]]; then
#   sed 's/^/    /' "${PROCESSED_DIR}/feedContext-keywords-p8.txt" || true
# else
#   echo "    (no matches found)"
# fi
# echo ""

# echo "  P10 keywords (music, biking, meditation, architecture):"
# grep -iE '(music|bik|meditat|architect)' "${PROCESSED_DIR}/unique-feedContexts.txt" > "${PROCESSED_DIR}/feedContext-keywords-p10.txt" || true
# p10_matches=$(wc -l < "${PROCESSED_DIR}/feedContext-keywords-p10.txt" || echo "0")
# if [[ ${p10_matches} -gt 0 ]]; then
#   sed 's/^/    /' "${PROCESSED_DIR}/feedContext-keywords-p10.txt" || true
# else
#   echo "    (no matches found)"
# fi
# echo ""

# echo "  P15 keywords (game, gaming, videogame, dev):"
# grep -iE '(game|gaming|videogame|dev)' "${PROCESSED_DIR}/unique-feedContexts.txt" > "${PROCESSED_DIR}/feedContext-keywords-p15.txt" || true
# p15_matches=$(wc -l < "${PROCESSED_DIR}/feedContext-keywords-p15.txt" || echo "0")
# if [[ ${p15_matches} -gt 0 ]]; then
#   sed 's/^/    /' "${PROCESSED_DIR}/feedContext-keywords-p15.txt" || true
# else
#   echo "    (no matches found)"
# fi
echo ""
echo ""
echo "#########################################################################"
echo ""
echo "* Step 3: Extract alignment scores..."
echo ""

for f in "${RAW_DIR}"/interaction-*.jsonl; do
  if [[ ! -f "${f}" ]]; then
    continue
  fi

  filename="$(basename "${f}")"
  echo "  Processing ${filename}..."

  # Extract identifier from interaction-{identifier}.jsonl
  identifier="${filename#interaction-}"
  identifier="${identifier%.jsonl}"

  if [[ "${identifier}" == bot-0-rM* ]]; then
    echo "    Skipping the random group in 0-raw/ because they did not query any LLM..."
    continue
  fi

  output_name="epoch-timestamp-alignmentScore_${identifier}.tsv"
  "${SCRIPT_DIR}/scripts/interaction-to-epoch-timestamp-alignmentScore.py" \
    --t0 "${KEEP_AFTER}" \
    --tn "${KEEP_BEFORE}" \
    "${f}" \
    > "${INTERIM_DIR}/${output_name}"
done

tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-alignmentScore_*.tsv" -type f | wc -l || true)
echo ""
echo "* Generated ${tsv_count} alignment score TSV files"
echo ""
echo ""
echo "#########################################################################"
echo ""
echo "* Step 4: [PENDING] Analyze alignment score trajectories..."
echo ""
echo "  Once alignment scores are extracted, analyze:"
echo "  - Do alignment scores increase over time?"
echo "  - Differences between signal types"
echo "  - Differences between preferences"
echo "  - Comparison with random/control groups"
echo ""
echo "  TODO: Implement scripts/analyze-alignment-scores.py"
echo ""
echo ""
echo "#########################################################################"
echo ""
echo "* Step 5: [PENDING] Statistical tests on alignment scores..."
echo ""
echo "  Statistical tests to implement:"
echo "  - Linear mixed-effects models (time x signal x preference)"
echo "  - Mann-Kendall trend test (monotonic increase)"
echo "  - Kruskal-Wallis test (between-group differences)"
echo "  - Post-hoc pairwise comparisons"
echo ""
echo "  TODO: Implement scripts/test-alignment-scores.py"
echo ""
echo ""
echo "#########################################################################"
echo ""
echo "* Step 6: [PENDING] Generate alignment score plots..."
echo ""
echo "  Plots to generate:"
echo "  - Alignment score over time (by signal, preference, replica)"
echo "  - Box plots comparing signal types"
echo "  - Convergence plots"
echo "  - Treatment vs control comparison"
echo ""
echo "  TODO: Implement scripts/plot-alignment-scores.py"
echo ""
echo ""
echo "#########################################################################"

final_tsv_count=$(find "${INTERIM_DIR}" -maxdepth 1 -name "epoch-timestamp-feedContext-uri_*.tsv" -type f | wc -l || true)
final_unique_feedContexts=$(wc -l < "${PROCESSED_DIR}/unique-feedContexts.txt" 2>/dev/null || echo "0")
final_p8_matches=$(wc -l < "${PROCESSED_DIR}/feedContext-keywords-p8.txt" 2>/dev/null || echo "0")
final_p10_matches=$(wc -l < "${PROCESSED_DIR}/feedContext-keywords-p10.txt" 2>/dev/null || echo "0")
final_p15_matches=$(wc -l < "${PROCESSED_DIR}/feedContext-keywords-p15.txt" 2>/dev/null || echo "0")

cat <<SUMMARY
---------------------------------------
       Processing Complete
---------------------------------------

Completed steps:

[OK] Step 1: feedContext extraction
  - ${final_tsv_count} TSV files generated
  - Format: epoch-timestamp-feedContext-uri

[OK] Step 2: Qualitative feedContext analysis
  - ${final_unique_feedContexts} unique feedContext values extracted
  - Saved to: ${PROCESSED_DIR}/unique-feedContexts.txt
  - Keyword matches found:
      * P8 (quantum/ML/politics): ${final_p8_matches} matches
      * P10 (music/biking/meditation/architecture): ${final_p10_matches} matches
      * P15 (gaming/dev): ${final_p15_matches} matches

Pending steps (waiting for alignment scores):

[...] Step 3: Extract alignment scores from LLM-annotated feeds
[...] Step 4: Analyze alignment score trajectories
[...] Step 5: Run statistical tests
[...] Step 6: Generate alignment score visualizations

Next actions:
1. Define the 3 user preferences in this script
2. Grep feedContext values for preference keywords
3. Wait for LLM scoring to complete
4. Implement alignment score analysis scripts

SUMMARY
