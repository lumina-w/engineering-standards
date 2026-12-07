#!/usr/bin/env bash
# Dispatches one workflow of lumina-w/engineering-standards as the
# lumina-w-scheduler GitHub App. The systemd timers of install.sh call it,
# standing in for GitHub's schedule, which skips most scheduled runs here.
#
#   dispatch.sh <workflow file> [input=value ...]
#   dispatch.sh repo-sync.yml dry_run=true
#
# Reads /etc/lumina-scheduler/config.env (APP_CLIENT_ID, and optionally
# APP_KEY_FILE, REPO, REF). The App needs only "Actions: read and write" on
# engineering-standards; its token lives ten minutes and is never printed.
# Needs curl, jq and openssl.
set -euo pipefail

config=${LUMINA_SCHEDULER_CONFIG:-/etc/lumina-scheduler/config.env}
[ -r "$config" ] || { echo "Cannot read $config." >&2; exit 1; }
# shellcheck disable=SC1090
. "$config"
: "${APP_CLIENT_ID:?APP_CLIENT_ID is missing in $config}"
key=${APP_KEY_FILE:-/etc/lumina-scheduler/app.pem}
repo=${REPO:-lumina-w/engineering-standards}
ref=${REF:-main}
api=${GITHUB_API_URL:-https://api.github.com}

workflow=${1:?usage: dispatch.sh <workflow file> [input=value ...]}
shift
[[ "$workflow" =~ ^[a-z0-9-]+\.yml$ ]] || { echo "Not a workflow file name: $workflow" >&2; exit 2; }
[ -r "$key" ] || { echo "Cannot read the App key $key." >&2; exit 1; }

b64url() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }

now=$(date +%s)
header=$(printf '{"alg":"RS256","typ":"JWT"}' | b64url)
payload=$(jq -cn --arg iss "$APP_CLIENT_ID" --argjson now "$now" \
  '{iat: ($now - 60), exp: ($now + 540), iss: $iss}' | b64url)
signature=$(printf '%s.%s' "$header" "$payload" | openssl dgst -sha256 -sign "$key" -binary | b64url)
jwt="$header.$payload.$signature"

call() {
  # call <token> <method> <path> [json body]; prints the body, fails on >= 400.
  local token=$1 method=$2 path=$3 body=${4:-}
  curl -fsS -X "$method" "$api$path" \
    -H "Authorization: Bearer $token" \
    -H "Accept: application/vnd.github+json" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    ${body:+--data "$body"}
}

installation=$(call "$jwt" GET "/repos/$repo/installation" | jq -r .id)
token=$(call "$jwt" POST "/app/installations/$installation/access_tokens" \
  "$(jq -cn --arg name "${repo#*/}" '{repositories: [$name], permissions: {actions: "write"}}')" | jq -r .token)

inputs='{}'
for pair in "$@"; do
  [[ "$pair" == *=* ]] || { echo "Input must be name=value: $pair" >&2; exit 2; }
  inputs=$(jq -c --arg k "${pair%%=*}" --arg v "${pair#*=}" '. + {($k): $v}' <<<"$inputs")
done
call "$token" POST "/repos/$repo/actions/workflows/$workflow/dispatches" \
  "$(jq -cn --arg ref "$ref" --argjson inputs "$inputs" '{ref: $ref, inputs: $inputs}')" >/dev/null
echo "Dispatched $workflow on $repo@$ref with $inputs."
