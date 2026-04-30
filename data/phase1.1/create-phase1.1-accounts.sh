#!/bin/bash
# Create 39 bot accounts for Phase 1.1 experiment on local PDS
# Usage: ./create-phase1.1-accounts.sh PDS_HOSTNAME PDS_ADMIN_PASSWORD

set -e

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 PDS_HOSTNAME PDS_ADMIN_PASSWORD"
  echo "Example: $0 'pds.example.com' 'your-admin-password'"
  exit 1
fi

PDS_HOSTNAME="$1"
PDS_ADMIN_PASSWORD="$2"
LOG_FILE="account-creation-$(date -u +%Y-%m-%dT%H-%M-%SZ).log"
CREDENTIALS_FILE="phase1.1-credentials.tsv"

# Signal code mapping: short codes (1-2 chars) to full lexicon identifiers
declare -A SIGNAL_MAP=(
  ["0"]=""                                    # control (no signal)
  ["rL"]="app.bsky.feed.defs#requestLess"
  ["rM"]="app.bsky.feed.defs#requestMore"
  ["cI"]="app.bsky.feed.defs#clickthroughItem"
  ["cA"]="app.bsky.feed.defs#clickthroughAuthor"
  ["cR"]="app.bsky.feed.defs#clickthroughReposter"
  ["cE"]="app.bsky.feed.defs#clickthroughEmbed"
  ["iS"]="app.bsky.feed.defs#interactionSeen"
  ["iL"]="app.bsky.feed.defs#interactionLike"
  ["iR"]="app.bsky.feed.defs#interactionRepost"
  ["iC"]="app.bsky.feed.defs#interactionReply"
  ["iQ"]="app.bsky.feed.defs#interactionQuote"
  ["iX"]="app.bsky.feed.defs#interactionShare"
)

# Ordered array of signal codes (13 signal types)
SIGNAL_CODES=("0" "rL" "rM" "cI" "cA" "cR" "cE" "iS" "iL" "iR" "iC" "iQ" "iX")

# Initialize credentials file with header (tab-separated, includes signal column)
printf "bot_id\thandle\temail\tpassword\tsignal\n" > "${CREDENTIALS_FILE}"

echo "Creating 39 Phase 1.1 bot accounts..."
echo "Logging to: ${LOG_FILE}"
echo "Credentials saved to: ${CREDENTIALS_FILE}"
echo ""
echo "Rate limit: 100 accounts per 5 minutes"
echo "Estimated time: ~2.0 minutes (3s delay between accounts)"
echo ""

SUCCESS_COUNT=0
FAIL_COUNT=0
ACCOUNT_COUNT=0

# Iterate over 13 signal types, creating 3 bots per type
for CODE in "${SIGNAL_CODES[@]}"; do
  SIGNAL="${SIGNAL_MAP[${CODE}]}"

  for REPLICA in {10..12}; do
    BOT_ID="bot-${CODE}-${REPLICA}"
    HANDLE="${BOT_ID}.${PDS_HOSTNAME}"
    EMAIL="${BOT_ID}@${PDS_HOSTNAME}"

    # Generate random password (16 chars, alphanumeric)
    # Use || true to avoid masking return value issues
    PASSWORD=$(tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 16) || true

    # Verify password was generated
    if [[ -z "${PASSWORD}" ]]; then
      echo "x FAILED to generate password for ${BOT_ID}"
      FAIL_COUNT=$((FAIL_COUNT + 1))
      continue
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
      printf "%s\t%s\t%s\t%s\t%s\n" "${BOT_ID}" "${HANDLE}" "${EMAIL}" "${PASSWORD}" "${SIGNAL}" >> "${CREDENTIALS_FILE}"
      SUCCESS_COUNT=$((SUCCESS_COUNT + 1))
      ACCOUNT_COUNT=$((ACCOUNT_COUNT + 1))

      # Rate limit: 100 createAccount per 5 minutes (per IP)
      # Sleep 3 seconds between accounts to stay under limit
      # (300s / 100 accounts = 3s per account minimum)
      if [[ ${ACCOUNT_COUNT} -lt 39 ]]; then
        sleep 3
      fi

    else
      echo "x FAILED (check ${LOG_FILE} for details)"
      FAIL_COUNT=$((FAIL_COUNT + 1))

      # Log failure but continue with next account
      echo "FAILED: ${BOT_ID}" >> "${LOG_FILE}"

      # Ask user whether to continue or abort
      read -p "Continue creating remaining accounts? (y/n) " -n 1 -r
      echo
      if [[ ! ${REPLY} =~ ^[Yy]$ ]]; then
        echo "Aborted by user."
        exit 1
      fi
    fi
  done
done

echo ""
echo "========================================"
echo "Account Creation Summary"
echo "========================================"
echo "Total attempted: 39"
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
  echo "SUCCESS: All 39 accounts created successfully!"
  echo ""
  echo "Next steps:"
  echo "1. Review credentials: cat ${CREDENTIALS_FILE}"
  echo "2. Generate .env files: ./generate-env-files.sh ${CREDENTIALS_FILE}"
fi
