#!/bin/bash
# Generate .env.account.* files from phase2.1-credentials.tsv
# Usage: ./generate-env-files-from-credentials.sh [CREDENTIALS_FILE]
#
# Expected TSV columns:
#   bot_id, handle, email, password, preference_code, preference,
#   signal, strategy, send_all_interactionseen

set -e

CREDENTIALS_FILE="${1:-phase2.1-credentials.tsv}"

if [[ ! -f "${CREDENTIALS_FILE}" ]]; then
  echo "Error: Credentials file not found: ${CREDENTIALS_FILE}"
  echo "Usage: $0 [CREDENTIALS_FILE]"
  echo "Example: $0 phase2.1-credentials.tsv"
  exit 1
fi

LINE_COUNT=$(wc -l < "${CREDENTIALS_FILE}")
if [[ ${LINE_COUNT} -lt 2 ]]; then
  echo "Error: Credentials file appears empty (only header or no content)"
  exit 1
fi

echo "Generating .env files from ${CREDENTIALS_FILE}..."
echo ""

SUCCESS_COUNT=0
SKIP_COUNT=0

while IFS= read -r line; do
  BOT_ID=$(echo "${line}"        | awk -F'\t' '{print $1}')
  HANDLE=$(echo "${line}"        | awk -F'\t' '{print $2}')
  _EMAIL=$(echo "${line}"        | awk -F'\t' '{print $3}')
  PASSWORD=$(echo "${line}"      | awk -F'\t' '{print $4}')
  _PREF_CODE=$(echo "${line}"    | awk -F'\t' '{print $5}')
  PREFERENCE=$(echo "${line}"    | awk -F'\t' '{print $6}')
  SIGNAL=$(echo "${line}"        | awk -F'\t' '{print $7}')
  STRATEGY=$(echo "${line}"      | awk -F'\t' '{print $8}')
  SEND_ALL_SEEN=$(echo "${line}" | awk -F'\t' '{print $9}')

  if [[ -z "${BOT_ID}" ]]; then
    continue
  fi

  if [[ "${HANDLE}" =~ \. ]]; then
    PDS_HOSTNAME="${HANDLE#*.}"
  else
    echo "Warning: Invalid handle format for ${BOT_ID}: ${HANDLE}"
    SKIP_COUNT=$((SKIP_COUNT + 1))
    continue
  fi

  ENV_FILE=".env.account.${BOT_ID}"

  {
    echo "BOT_PDS=\"https://${PDS_HOSTNAME}\""
    echo "BOT_HANDLE=\"${HANDLE}\""
    echo "BOT_PASSWORD=\"${PASSWORD}\""

    if [[ -n "${SIGNAL}" ]]; then
      echo "BOT_SIGNAL=\"${SIGNAL}\""
    fi

    if [[ -n "${STRATEGY}" ]]; then
      echo "BOT_STRATEGY=\"${STRATEGY}\""
    fi

    if [[ -n "${PREFERENCE}" ]]; then
      echo "BOT_PREFERENCE=\"${PREFERENCE}\""
    fi

    if [[ "${SEND_ALL_SEEN}" == "true" ]]; then
      echo "BOT_SEND_ALL_INTERACTIONSEEN=\"true\""
    fi
  } > "${ENV_FILE}"

  echo "Created: ${ENV_FILE}"
  SUCCESS_COUNT=$((SUCCESS_COUNT + 1))
done < <(tail -n +2 "${CREDENTIALS_FILE}" || true)

echo ""
echo "========================================"
echo "Generation Summary"
echo "========================================"
echo "Successfully created: ${SUCCESS_COUNT} files"
echo "Skipped: ${SKIP_COUNT}"
echo ""
echo "Next steps:"
echo "1. Verify files: ls -lh .env.account.*"
echo "2. Test one bot: pnpm start"
echo "3. Check config loading works properly"
