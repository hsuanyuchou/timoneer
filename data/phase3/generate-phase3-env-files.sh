#!/bin/bash
# Generate .env.account.* files from phase3-credentials.tsv
# Usage: ./generate-phase3-env-files.sh [CREDENTIALS_FILE]
#
# Expected TSV columns:
#   bot_id, handle, email, password, strategy, prefcode

set -e

CREDENTIALS_FILE="${1:-phase3-credentials.tsv}"

if [[ ! -f "${CREDENTIALS_FILE}" ]]; then
  echo "Error: Credentials file not found: ${CREDENTIALS_FILE}"
  echo "Usage: $0 [CREDENTIALS_FILE]"
  echo "Example: $0 phase3-credentials.tsv"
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
  BOT_ID=$(echo "${line}"    | awk -F'\t' '{print $1}')
  HANDLE=$(echo "${line}"    | awk -F'\t' '{print $2}')
  _EMAIL=$(echo "${line}"    | awk -F'\t' '{print $3}')
  PASSWORD=$(echo "${line}"  | awk -F'\t' '{print $4}')
  STRATEGY=$(echo "${line}"  | awk -F'\t' '{print $5}')
  PREF_CODE=$(echo "${line}" | awk -F'\t' '{print $6}')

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
    echo "BOT_STRATEGY=\"${STRATEGY}\""

    if [[ -n "${PREF_CODE}" ]]; then
      echo "BOT_PREFCODE=\"${PREF_CODE}\""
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
echo "1. Verify files: ls -lh .env.account.bot3-*"
echo "2. Test one bot: pnpm start"
echo "3. Check config loading works properly"
