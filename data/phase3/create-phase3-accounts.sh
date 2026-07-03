#!/bin/bash
# Create bot accounts for Phase 3 experiment on local PDS
# Usage: ./create-phase3-accounts.sh PDS_HOSTNAME PDS_ADMIN_PASSWORD
#
# Account count (see data/phase3/DESIGN.md, "Account Count"):
#   Shared baselines: bot3-0-0-{0..2} (3), bot3-0-rM-{0..2} (3)      =   6 bots
#   Treatment arms:   bot3-{pref}-{strategy}-{0..2}                  = 720 bots
#     12 preferences x 20 strategies x 3 replicas
#   (public feed needs no account and is handled by the app directly)
#
# Total: 726 bots created by this script.
#
# The 6 shared baseline accounts are created first so floor-data collection
# (RQ3.4 normalization) can start without waiting on the full treatment matrix.

set -e

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 PDS_HOSTNAME PDS_ADMIN_PASSWORD"
  echo "Example: $0 'pds.example.com' 'your-admin-password'"
  exit 1
fi

PDS_HOSTNAME="$1"
PDS_ADMIN_PASSWORD="$2"
LOG_FILE="account-creation-$(date -u +%Y-%m-%dT%H-%M-%SZ).log"
CREDENTIALS_FILE="phase3-credentials.tsv"

PREFERENCE_CODES=(E0 E8 Ea Ef P0b P0e P1b P1e P2b P2e P3b P3e)
STRATEGIES=(rL rM cI cA cR cE iS iL iR iC iQ iX rLN1 rLN3 rMN1 rMN3 rLrM rLrMN1 rLrMN3 all)

TOTAL_ACCOUNTS=$((6 + ${#PREFERENCE_CODES[@]} * ${#STRATEGIES[@]} * 3))

printf "bot_id\thandle\temail\tpassword\tstrategy\tprefcode\n" > "${CREDENTIALS_FILE}"

echo "Creating ${TOTAL_ACCOUNTS} Phase 3 bot accounts..."
echo "Logging to: ${LOG_FILE}"
echo "Credentials saved to: ${CREDENTIALS_FILE}"
echo ""

SUCCESS_COUNT=0

create_account() {
  local BOT_ID="$1"
  local STRATEGY="$2"
  local PREF_CODE="$3"

  local HANDLE="${BOT_ID}.${PDS_HOSTNAME}"
  local EMAIL="${BOT_ID}@${PDS_HOSTNAME}"
  local PASSWORD
  PASSWORD=$(tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 16) || true

  if [[ -z "${PASSWORD}" ]]; then
    echo "Aborting: failed to generate password for ${BOT_ID}."
    exit 1
  fi

  echo -n "Creating ${BOT_ID}... "

  if docker exec pds goat pds admin account create \
    --admin-password "${PDS_ADMIN_PASSWORD}" \
    --handle "${HANDLE}" \
    --email "${EMAIL}" \
    --password "${PASSWORD}" \
    >> "${LOG_FILE}" 2>&1; then

    echo "OK"
    printf "%s\t%s\t%s\t%s\t%s\t%s\n" \
      "${BOT_ID}" "${HANDLE}" "${EMAIL}" "${PASSWORD}" \
      "${STRATEGY}" "${PREF_CODE}" >> "${CREDENTIALS_FILE}"
    SUCCESS_COUNT=$((SUCCESS_COUNT + 1))

    sleep 3
  else
    echo "x FAILED"
    echo "FAILED: ${BOT_ID}" >> "${LOG_FILE}"
    echo "Aborting: ${BOT_ID} failed to create. See ${LOG_FILE} for details."
    exit 1
  fi
}

echo "=== Shared Baselines (6 bots) ==="
for REPLICA in {0..2}; do
  create_account "bot3-0-0-${REPLICA}" "0-0" ""
done
for REPLICA in {0..2}; do
  create_account "bot3-0-rM-${REPLICA}" "0-rM" ""
done

echo ""
echo "=== Treatment Arms (720 bots) ==="

for PREF_CODE in "${PREFERENCE_CODES[@]}"; do
  echo ""
  echo "--- Preference ${PREF_CODE} ---"

  for STRATEGY in "${STRATEGIES[@]}"; do
    echo "  ${STRATEGY} (3 bots)"
    for REPLICA in {0..2}; do
      create_account "bot3-${PREF_CODE}-${STRATEGY}-${REPLICA}" "${STRATEGY}" "${PREF_CODE}"
    done
  done
done

echo ""
echo "========================================"
echo "Account Creation Summary"
echo "========================================"
echo "SUCCESS: All ${SUCCESS_COUNT}/${TOTAL_ACCOUNTS} accounts created successfully!"
echo ""
echo "Credentials saved to: ${CREDENTIALS_FILE}"
echo "Full log: ${LOG_FILE}"
echo ""
echo "Next steps:"
echo "1. Review credentials: cat ${CREDENTIALS_FILE}"
echo "2. Generate .env files: ./generate-phase3-env-files.sh ${CREDENTIALS_FILE}"
