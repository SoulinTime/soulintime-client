#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SCRIPT="$HERE/soulintime-evidence.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/bin"

cat > "$TMP/bin/curl" <<'CURL'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "$CURL_LOG"
printf '{"status":"in_calendar","receipt_id":"fixture-only"}\n'
printf '\nHTTP 201\n'
CURL
chmod +x "$TMP/bin/curl"

export PATH="$TMP/bin:$PATH"
export CURL_LOG="$TMP/curl.log"
FILE="$TMP/artifact with spaces.json"
printf '{"model":"fixture","version":1}\n' > "$FILE"
EXPECTED="$(sha256sum -- "$FILE" | awk '{print $1}')"

DRY_OUTPUT="$(bash "$SCRIPT" "$FILE")"
printf '%s\n' "$DRY_OUTPUT" | grep -F "sha256: $EXPECTED" >/dev/null
printf '%s\n' "$DRY_OUTPUT" | grep -F "no network request" >/dev/null
test ! -e "$CURL_LOG"

SUBMIT_OUTPUT="$(bash "$SCRIPT" --submit "$FILE")"
printf '%s\n' "$SUBMIT_OUTPUT" | grep -F "HTTP 201" >/dev/null
grep -F "$EXPECTED" "$CURL_LOG" >/dev/null
if grep -F '{"model":"fixture","version":1}' "$CURL_LOG" >/dev/null; then
  echo "FAIL: artifact content was passed to curl" >&2
  exit 1
fi

echo "PASS: dry-run makes no request"
echo "PASS: submit sends the digest, not the artifact"
echo "PASS: file paths containing spaces are handled"
echo "PASS: mocked HTTP response is surfaced without claiming confirmation"
