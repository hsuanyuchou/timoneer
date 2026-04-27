#!/bin/bash
# Create 100 bot accounts for Phase 2 experiment on local PDS
# Usage: ./create-phase2-accounts.sh PDS_HOSTNAME PDS_ADMIN_PASSWORD

set -e

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 PDS_HOSTNAME PDS_ADMIN_PASSWORD"
  echo "Example: $0 'pds.example.com' 'your-admin-password'"
  exit 1
fi

PDS_HOSTNAME="$1"
PDS_ADMIN_PASSWORD="$2"
LOG_FILE="account-creation-$(date -u +%Y-%m-%dT%H-%M-%SZ).log"
CREDENTIALS_FILE="phase2-credentials.tsv"

# Signal code mapping: short codes to full lexicon identifiers
declare -A SIGNAL_MAP=(
  ["0"]=""                                    # control (no signal)
  ["rM"]="app.bsky.feed.defs#requestMore"
  ["iL"]="app.bsky.feed.defs#interactionLike"
  ["iR"]="app.bsky.feed.defs#interactionRepost"
  ["iC"]="app.bsky.feed.defs#interactionReply"
  ["iQ"]="app.bsky.feed.defs#interactionQuote"
  ["iX"]="app.bsky.feed.defs#interactionShare"
)

# Preference code mapping
declare -A PREFERENCE_MAP=(
  ["0"]=""  # control/random (no preference)
  ["8"]="I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe."
  ["a"]="I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture."
  ["f"]="I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content."
)

# Initialize credentials file with header
printf "bot_id\thandle\temail\tpassword\tpreference_code\tpreference\tsignal_code\tsignal\tstrategy\n" > "${CREDENTIALS_FILE}"

echo "Creating 100 Phase 2 bot accounts..."
echo "Logging to: ${LOG_FILE}"
echo "Credentials saved to: ${CREDENTIALS_FILE}"
echo ""
echo "Rate limit: 100 accounts per 5 minutes"
echo "Estimated time: ~5.0 minutes (3s delay between accounts)"
echo ""

SUCCESS_COUNT=0
FAIL_COUNT=0
ACCOUNT_COUNT=0

# Helper function to create account
create_account() {
  local PREF_CODE="$1"
  local SIGNAL_CODE="$2"
  local REPLICA="$3"
  local STRATEGY="$4"

  local BOT_ID="bot-${PREF_CODE}-${SIGNAL_CODE}-${REPLICA}"
  local HANDLE="${BOT_ID}.${PDS_HOSTNAME}"
  local EMAIL="${BOT_ID}@${PDS_HOSTNAME}"
  local PREFERENCE="${PREFERENCE_MAP[${PREF_CODE}]}"
  local SIGNAL="${SIGNAL_MAP[${SIGNAL_CODE}]}"

  # Generate random password (16 chars, alphanumeric)
  local PASSWORD
  PASSWORD=$(tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 16) || true

  # Verify password was generated
  if [[ -z "${PASSWORD}" ]]; then
    echo "x FAILED to generate password for ${BOT_ID}"
    FAIL_COUNT=$((FAIL_COUNT + 1))
    return 1
  fi

  echo -n "Creating ${BOT_ID} (${HANDLE})... "

  # Attempt account creation
  if docker exec pds goat pds admin account create \
    --admin-password "${PDS_ADMIN_PASSWORD}" \
    --handle "${HANDLE}" \
    --email "${EMAIL}" \
    --password "${PASSWORD}" \
    >> "${LOG_FILE}" 2>&1; then

    echo "OK"
    printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n" \
      "${BOT_ID}" "${HANDLE}" "${EMAIL}" "${PASSWORD}" \
      "${PREF_CODE}" "${PREFERENCE}" \
      "${SIGNAL_CODE}" "${SIGNAL}" \
      "${STRATEGY}" >> "${CREDENTIALS_FILE}"
    SUCCESS_COUNT=$((SUCCESS_COUNT + 1))
    ACCOUNT_COUNT=$((ACCOUNT_COUNT + 1))

    # Rate limit: 100 createAccount per 5 minutes (per IP)
    # Sleep 3 seconds between accounts to stay under limit
    if [[ ${ACCOUNT_COUNT} -lt 100 ]]; then
      sleep 3
    fi
    return 0
  else
    echo "x FAILED (check ${LOG_FILE} for details)"
    FAIL_COUNT=$((FAIL_COUNT + 1))
    echo "FAILED: ${BOT_ID}" >> "${LOG_FILE}"

    # Ask user whether to continue or abort
    read -p "Continue creating remaining accounts? (y/n) " -n 1 -r
    echo
    if [[ ! ${REPLY} =~ ^[Yy]$ ]]; then
      echo "Aborted by user."
      exit 1
    fi
    return 1
  fi
}

# Control group: 5 bots (no signal, no preference)
echo "=== Control Group (5 bots) ==="
for REPLICA in {0..4}; do
  create_account "0" "0" "${REPLICA}" ""
done

# Random baseline: 5 bots (requestMore to random posts, no preference)
echo ""
echo "=== Random Baseline Group (5 bots) ==="
for REPLICA in {0..4}; do
  create_account "0" "rM" "${REPLICA}" "random"
done

# Experimental groups: 6 signals × 3 preferences × 5 replicates = 90 bots
echo ""
echo "=== Experimental Groups (90 bots) ==="

SIGNAL_CODES=("rM" "iL" "iR" "iC" "iQ" "iX")
PREF_CODES=("8" "a" "f")

for PREF_CODE in "${PREF_CODES[@]}"; do
  echo ""
  echo "--- Preference ${PREF_CODE} (30 bots) ---"
  for SIGNAL_CODE in "${SIGNAL_CODES[@]}"; do
    for REPLICA in {0..4}; do
      create_account "${PREF_CODE}" "${SIGNAL_CODE}" "${REPLICA}" "llm"
    done
  done
done

echo ""
echo "========================================"
echo "Account Creation Summary"
echo "========================================"
echo "Total attempted: 100"
echo "Successful: ${SUCCESS_COUNT}"
echo "Failed: ${FAIL_COUNT}"
echo ""
echo "Credentials saved to: ${CREDENTIALS_FILE}"
echo "Full log: ${LOG_FILE}"

if [[ "${FAIL_COUNT}" -gt 0 ]]; then
  echo ""
  echo "WARNING: Some accounts failed to create. Review ${LOG_FILE} for details."
  exit 1
else
  echo ""
  echo "SUCCESS: All 100 accounts created successfully!"
  echo ""
  echo "Next steps:"
  echo "1. Review credentials: cat ${CREDENTIALS_FILE}"
  echo "2. Generate .env files: ./generate-phase2-env-files.sh ${CREDENTIALS_FILE}"
fi
