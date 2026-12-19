#!/usr/bin/env bash
# Provider-neutral CI helper. Dry-run by default. Only the SHA-256 leaves the runner.
# Usage:
#   ./soulintime-evidence.sh path/to/release-manifest.json
#   ./soulintime-evidence.sh --submit path/to/release-manifest.json
#
# --submit creates a receipt. It is an external write and must be an intentional CI step.
# This helper never uploads the file, polls, retries, or claims Bitcoin confirmation.

set -euo pipefail

API_URL="https://soulintime.com/functions/apiV1Receipts"
SUBMIT=0

if [ "$#" -gt 0 ] && [ "$1" = "--submit" ]; then
  SUBMIT=1
  shift
fi

if [[ $# -ne 1 || ! -f "$1" ]]; then
  echo "Usage: $0 [--submit] FILE" >&2
  exit 2
fi

FILE="$1"
HASH="$(sha256sum -- "$FILE" | awk '{print $1}')"

if [[ ! "$HASH" =~ ^[0-9a-f]{64}$ ]]; then
  echo "Could not compute a valid SHA-256 digest." >&2
  exit 2
fi

printf 'file: %s\nsha256: %s\n' "$FILE" "$HASH"

if [[ "$SUBMIT" -ne 1 ]]; then
  printf 'mode: dry-run (no network request, no receipt created)\n'
  printf 'To intentionally request a receipt, rerun with --submit.\n'
  exit 0
fi

echo "mode: submit (sending the SHA-256 digest only; the file is not uploaded)"
echo "No automatic retry or polling will occur."
curl --silent --show-error \
  --request POST "$API_URL" \
  --header "Content-Type: application/json" \
  --header "X-SoulInTime-Client: cloud-ai-workload-example" \
  --data "{\"hash\":\"$HASH\"}" \
  --write-out '\nHTTP %{http_code}\n'

echo "IMPORTANT: a receipt may be pending. Do not cite a Bitcoin block unless a confirmed statement and cite are returned by the verification endpoint."
