#!/bin/bash
# Generate .env.account.* files from phase1.1-credentials.tsv
# Usage: ./generate-env-files-from-credentials.sh [CREDENTIALS_FILE]

set -e

CREDENTIALS_FILE="${1:-phase1.1-credentials.tsv}"

if [[ ! -f "${CREDENTIALS_FILE}" ]]; then
  echo "Error: Credentials file not found: ${CREDENTIALS_FILE}"
  echo "Usage: $0 [CREDENTIALS_FILE]"
  echo "Example: $0 phase1.1-credentials.tsv"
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
# Use process substitution instead of pipe to avoid subshell
while IFS=$'\t' read -r BOT_ID HANDLE _EMAIL PASSWORD SIGNAL; do
  # Skip empty lines
  if [[ -z "${BOT_ID}" ]]; then
    continue
  fi

  ENV_FILE=".env.account.${BOT_ID}"

  # Extract PDS hostname from handle (everything after first dot)
  # e.g., bot-rM-10.pds.example.com -> pds.example.com
  if [[ "${HANDLE}" =~ \. ]]; then
    PDS_HOSTNAME="${HANDLE#*.}"
  else
    echo "Warning: Invalid handle format for ${BOT_ID}: ${HANDLE}"
    SKIP_COUNT=$((SKIP_COUNT + 1))
    continue
  fi

  PDS_URL="https://${PDS_HOSTNAME}"

  # Create .env file
  # All values are double-quoted for safety (especially BOT_SIGNAL which contains #)
  {
    echo "BOT_PDS=\"${PDS_URL}\""
    echo "BOT_HANDLE=\"${HANDLE}\""
    echo "BOT_PASSWORD=\"${PASSWORD}\""

    # Only add BOT_SIGNAL if it's not empty
    if [[ -n "${SIGNAL}" ]]; then
      echo "BOT_SIGNAL=\"${SIGNAL}\""
    else
      echo "# No BOT_SIGNAL configured - control account"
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
