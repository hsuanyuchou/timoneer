#!/bin/bash
# Generate .env.account.* files from phase2-credentials.tsv
# Usage: ./generate-env-files-from-credentials.sh [CREDENTIALS_FILE]

set -e

CREDENTIALS_FILE="${1:-phase2-credentials.tsv}"

if [[ ! -f "${CREDENTIALS_FILE}" ]]; then
  echo "Error: Credentials file not found: ${CREDENTIALS_FILE}"
  echo "Usage: $0 [CREDENTIALS_FILE]"
  echo "Example: $0 phase2-credentials.tsv"
  exit 1
fi

# Check if file has content beyond header
LINE_COUNT=$(wc -l < "${CREDENTIALS_FILE}")
if [[ ${LINE_COUNT} -lt 2 ]]; then
  echo "Error: Credentials file appears empty (only header or no content)"
  exit 1
fi

echo "Generating .env files from ${CREDENTIALS_FILE}..."
echo ""

SUCCESS_COUNT=0
SKIP_COUNT=0

# Read TSV file, skip header line
# Expected columns: bot_id, handle, email, password, preference_code, preference, signal_code, signal, strategy
# Use awk to properly handle empty fields in TSV
# Use process substitution to avoid subshell and preserve counter variables
while IFS= read -r line; do
  # Use awk to extract fields, handling empty values correctly
  BOT_ID=$(echo "${line}" | awk -F'\t' '{print $1}')
  HANDLE=$(echo "${line}" | awk -F'\t' '{print $2}')
  _EMAIL=$(echo "${line}" | awk -F'\t' '{print $3}')
  PASSWORD=$(echo "${line}" | awk -F'\t' '{print $4}')
  _PREF_CODE=$(echo "${line}" | awk -F'\t' '{print $5}')
  PREFERENCE=$(echo "${line}" | awk -F'\t' '{print $6}')
  _SIGNAL_CODE=$(echo "${line}" | awk -F'\t' '{print $7}')
  SIGNAL=$(echo "${line}" | awk -F'\t' '{print $8}')
  STRATEGY=$(echo "${line}" | awk -F'\t' '{print $9}')

  # Skip empty lines
  if [[ -z "${BOT_ID}" ]]; then
    continue
  fi

  ENV_FILE=".env.account.${BOT_ID}"

  # Extract PDS hostname from handle (everything after first dot)
  # e.g., bot-8-rM-0.bsky.social -> bsky.social
  if [[ "${HANDLE}" =~ \. ]]; then
    PDS_HOSTNAME="${HANDLE#*.}"
  else
    echo "Warning: Invalid handle format for ${BOT_ID}: ${HANDLE}"
    SKIP_COUNT=$((SKIP_COUNT + 1))
    continue
  fi

  PDS_URL="https://${PDS_HOSTNAME}"

  # Create .env file
  # All values are double-quoted for safety
  {
    echo "BOT_PDS=\"${PDS_URL}\""
    echo "BOT_HANDLE=\"${HANDLE}\""
    echo "BOT_PASSWORD=\"${PASSWORD}\""

    # Control accounts: no signal, strategy, or preference
    # Treat "0" as empty (0 = control in naming convention)
    if [[ -z "${SIGNAL}" || "${SIGNAL}" == "0" ]]; then
      echo "# Control account - no signal configured"
    else
      # Non-control accounts: add signal, and optionally strategy/preference
      echo "BOT_SIGNAL=\"${SIGNAL}\""

      # Only add BOT_STRATEGY if it's not empty and not "0"
      if [[ -n "${STRATEGY}" && "${STRATEGY}" != "0" ]]; then
        echo "BOT_STRATEGY=\"${STRATEGY}\""
      fi

      # Only add BOT_PREFERENCE if it's not empty
      # Random baseline bots should not have preference
      if [[ -n "${PREFERENCE}" ]]; then
        echo "BOT_PREFERENCE=\"${PREFERENCE}\""
      fi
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
