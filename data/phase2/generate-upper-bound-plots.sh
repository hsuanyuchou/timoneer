#!/bin/bash
# Generate all 39 upper bound plots for Phase 2 analysis
# Naming: upper-bound-{group}-{stage}-{scorer}-{preference}.png

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="${SCRIPT_DIR}/1-interim"
FIG_DIR="${SCRIPT_DIR}/figures"
PLOT_SCRIPT="${SCRIPT_DIR}/scripts/plot-alignmentScore-mean-95ci.py"
MAX_EPOCH=144

# Create figures directory
mkdir -p "${FIG_DIR}"

echo "Generating Phase 2 upper bound plots..."
echo "Data: ${DATA_DIR}"
echo "Output: ${FIG_DIR}"
echo ""

# ============================================================================
# TRAINING PLOTS (3 plots)
# ============================================================================
echo "==> Generating training plots (3)..."

# P8 (preference 8) - bot-8-* (exclude _haiku and _opus suffixes)
echo "  - Training group 8..."
mapfile -t files < <(find "${DATA_DIR}" -name 'epoch-timestamp-alignmentScore_bot-8-*.tsv' ! -name '*_haiku.tsv' ! -name '*_opus.tsv' | sort || true)
"${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" "${files[@]}" > "${FIG_DIR}/upper-bound-8.png"

# P10 (preference a) - bot-a-*
echo "  - Training group a..."
mapfile -t files < <(find "${DATA_DIR}" -name 'epoch-timestamp-alignmentScore_bot-a-*.tsv' ! -name '*_haiku.tsv' ! -name '*_opus.tsv' | sort || true)
"${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" "${files[@]}" > "${FIG_DIR}/upper-bound-a.png"

# P15 (preference f) - bot-f-*
echo "  - Training group f..."
mapfile -t files < <(find "${DATA_DIR}" -name 'epoch-timestamp-alignmentScore_bot-f-*.tsv' ! -name '*_haiku.tsv' ! -name '*_opus.tsv' | sort || true)
"${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" "${files[@]}" > "${FIG_DIR}/upper-bound-f.png"

echo "[OK] Training plots: 3/39"
echo ""

# ============================================================================
# VALIDATION PLOTS - HAIKU (18 plots)
# ============================================================================
echo "==> Generating validation plots with Haiku (18)..."

# For each preference (8, a, f)
for PREF in 8 a f; do
  echo "  Preference ${PREF}:"

  # Random group (bot-0-rM-*)
  echo "    - Random..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-0-rM-*-"${PREF}"_haiku.tsv \
    > "${FIG_DIR}/upper-bound-random-haiku-${PREF}.png"

  # Control group (null)
  echo "    - Control (null)..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-0-0-*-"${PREF}"_haiku.tsv \
    > "${FIG_DIR}/upper-bound-null-haiku-${PREF}.png"

  # Public
  echo "    - Public..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_public-"${PREF}"_haiku.tsv \
    > "${FIG_DIR}/upper-bound-public-haiku-${PREF}.png"

  # P8 group (8)
  echo "    - Group 8..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-8-*-"${PREF}"_haiku.tsv \
    > "${FIG_DIR}/upper-bound-8-haiku-${PREF}.png"

  # P10 group (a)
  echo "    - Group a..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-a-*-"${PREF}"_haiku.tsv \
    > "${FIG_DIR}/upper-bound-a-haiku-${PREF}.png"

  # P15 group (f)
  echo "    - Group f..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-f-*-"${PREF}"_haiku.tsv \
    > "${FIG_DIR}/upper-bound-f-haiku-${PREF}.png"
done

echo "[OK] Validation plots: 21/39"
echo ""

# ============================================================================
# TEST PLOTS - OPUS (18 plots)
# ============================================================================
echo "==> Generating test plots with Opus (18)..."

# For each preference (8, a, f)
for PREF in 8 a f; do
  echo "  Preference ${PREF}:"

  # Random group (bot-0-rM-*)
  echo "    - Random..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-0-rM-*-"${PREF}"_opus.tsv \
    > "${FIG_DIR}/upper-bound-random-opus-${PREF}.png"

  # Control group (null)
  echo "    - Control (null)..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-0-0-*-"${PREF}"_opus.tsv \
    > "${FIG_DIR}/upper-bound-null-opus-${PREF}.png"

  # Public
  echo "    - Public..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_public-"${PREF}"_opus.tsv \
    > "${FIG_DIR}/upper-bound-public-opus-${PREF}.png"

  # P8 group (8)
  echo "    - Group 8..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-8-*-"${PREF}"_opus.tsv \
    > "${FIG_DIR}/upper-bound-8-opus-${PREF}.png"

  # P10 group (a)
  echo "    - Group a..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-a-*-"${PREF}"_opus.tsv \
    > "${FIG_DIR}/upper-bound-a-opus-${PREF}.png"

  # P15 group (f)
  echo "    - Group f..."
  "${PLOT_SCRIPT}" --max-epoch "${MAX_EPOCH}" \
    "${DATA_DIR}"/epoch-timestamp-alignmentScore_bot-f-*-"${PREF}"_opus.tsv \
    > "${FIG_DIR}/upper-bound-f-opus-${PREF}.png"
done

echo "[OK] Test plots: 39/39"
echo ""

echo "=========================================="
echo "[OK] All 39 plots generated!"
echo "=========================================="
echo ""
echo "Output: ${FIG_DIR}"
echo ""
echo "Summary:"
echo "  Training:    3 plots"
echo "  Validation: 18 plots (Haiku)"
echo "  Test:       18 plots (Opus)"
echo "  Total:      39 plots"
