#!/bin/bash
# Create 100 bot accounts for Phase 2.1 experiment on local PDS
# Usage: ./create-phase2.1-accounts.sh PDS_HOSTNAME PDS_ADMIN_PASSWORD
#
# Conditions (7 × 3 preferences × 5 replicates = 75 experimental + 5 control + 5 random = 85 bots):
#   Control:        bot-0-iS0-{0..4}       (no signal, interactionSeen only)
#   Random rM:      bot-0-iSrM-{0..4}      (requestMore to random post + interactionSeen)
#   pos1-no-seen:   bot-{pref}-00rM-{0..4} (requestMore top-1, no interactionSeen)
#   pos1:           bot-{pref}-iSrM-{0..4} (requestMore top-1 + interactionSeen)
#   top-and-bottom: bot-{pref}-iSrMrL-{0..4}
#   top3:           bot-{pref}-iSrM3-{0..4}
#   top5:           bot-{pref}-iSrM5-{0..4}
#   topN:           bot-{pref}-iSrMN-{0..4}

set -e

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 PDS_HOSTNAME PDS_ADMIN_PASSWORD"
  echo "Example: $0 'pds.example.com' 'your-admin-password'"
  exit 1
fi

PDS_HOSTNAME="$1"
PDS_ADMIN_PASSWORD="$2"
LOG_FILE="account-creation-$(date -u +%Y-%m-%dT%H-%M-%SZ).log"
CREDENTIALS_FILE="phase2.1-credentials.tsv"

declare -A PREFERENCE_MAP=(
  ["0"]=""
  ["8"]="I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe."
  ["a"]="I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture."
  ["f"]="I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content."
)

printf "bot_id\thandle\temail\tpassword\tpreference_code\tpreference\tsignal\tstrategy\tsend_all_interactionseen\n" > "${CREDENTIALS_FILE}"

echo "Creating 100 Phase 2.1 bot accounts..."
echo "Logging to: ${LOG_FILE}"
echo "Credentials saved to: ${CREDENTIALS_FILE}"
echo ""

SUCCESS_COUNT=0
FAIL_COUNT=0
ACCOUNT_COUNT=0

create_account() {
  local BOT_ID="$1"
  local PREF_CODE="$2"
  local SIGNAL="$3"
  local STRATEGY="$4"
  local SEND_ALL_SEEN="$5"

  local HANDLE="${BOT_ID}.${PDS_HOSTNAME}"
  local EMAIL="${BOT_ID}@${PDS_HOSTNAME}"
  local PREFERENCE="${PREFERENCE_MAP[${PREF_CODE}]}"
  local PASSWORD
  PASSWORD=$(tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 16) || true

  if [[ -z "${PASSWORD}" ]]; then
    echo "x FAILED to generate password for ${BOT_ID}"
    FAIL_COUNT=$((FAIL_COUNT + 1))
    return 1
  fi

  echo -n "Creating ${BOT_ID}... "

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
      "${SIGNAL}" "${STRATEGY}" "${SEND_ALL_SEEN}" >> "${CREDENTIALS_FILE}"
    SUCCESS_COUNT=$((SUCCESS_COUNT + 1))
    ACCOUNT_COUNT=$((ACCOUNT_COUNT + 1))

    if [[ ${ACCOUNT_COUNT} -lt 100 ]]; then
      sleep 3
    fi
    return 0
  else
    echo "x FAILED (check ${LOG_FILE} for details)"
    FAIL_COUNT=$((FAIL_COUNT + 1))
    echo "FAILED: ${BOT_ID}" >> "${LOG_FILE}"

    read -p "Continue creating remaining accounts? (y/n) " -n 1 -r
    echo
    if [[ ! ${REPLY} =~ ^[Yy]$ ]]; then
      echo "Aborted by user."
      exit 1
    fi
    return 1
  fi
}

SIGNAL_MORE="app.bsky.feed.defs#requestMore"

echo "=== Control Group (5 bots) ==="
for REPLICA in {0..4}; do
  create_account "bot-0-iS0-${REPLICA}" "0" "" "" "true"
done

echo ""
echo "=== Random rM Group (5 bots) ==="
for REPLICA in {0..4}; do
  create_account "bot-0-iSrM-${REPLICA}" "0" "${SIGNAL_MORE}" "random" "true"
done

echo ""
echo "=== Experimental Groups (90 bots) ==="

PREF_CODES=("8" "a" "f")

for PREF_CODE in "${PREF_CODES[@]}"; do
  echo ""
  echo "--- Preference ${PREF_CODE} ---"

  echo "  pos1-no-seen (5 bots)"
  for REPLICA in {0..4}; do
    create_account "bot-${PREF_CODE}-00rM-${REPLICA}" "${PREF_CODE}" "${SIGNAL_MORE}" "llm" ""
  done

  echo "  pos1 (5 bots)"
  for REPLICA in {0..4}; do
    create_account "bot-${PREF_CODE}-iSrM-${REPLICA}" "${PREF_CODE}" "${SIGNAL_MORE}" "llm" "true"
  done

  echo "  top-and-bottom (5 bots)"
  for REPLICA in {0..4}; do
    create_account "bot-${PREF_CODE}-iSrMrL-${REPLICA}" "${PREF_CODE}" "${SIGNAL_MORE}" "llm-top-and-bottom" "true"
  done

  echo "  top3 (5 bots)"
  for REPLICA in {0..4}; do
    create_account "bot-${PREF_CODE}-iSrM3-${REPLICA}" "${PREF_CODE}" "${SIGNAL_MORE}" "llm-top3" "true"
  done

  echo "  top5 (5 bots)"
  for REPLICA in {0..4}; do
    create_account "bot-${PREF_CODE}-iSrM5-${REPLICA}" "${PREF_CODE}" "${SIGNAL_MORE}" "llm-top5" "true"
  done

  echo "  topN (5 bots)"
  for REPLICA in {0..4}; do
    create_account "bot-${PREF_CODE}-iSrMN-${REPLICA}" "${PREF_CODE}" "${SIGNAL_MORE}" "llm-topN" "true"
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
  echo "2. Generate .env files: ./generate-phase2.1-env-files.sh ${CREDENTIALS_FILE}"
fi
