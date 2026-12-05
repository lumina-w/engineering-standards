#!/usr/bin/env bash
# One slot of an image runner: keeps exactly one idle just-in-time runner
# registered in the product's build group, runs it for one job in a --rm
# sysbox container, then registers the next one.
#
# Configuration (environment, from the systemd unit):
#   PRODUCT            product slug, e.g. mikairo
#   SLOT               slot number, e.g. 1
#   RUNNER_GROUP_ID    id of the group <product>-build
#   ORG                organization, default lumina-w
#   IMAGE              runner image, default lumina-w/image-runner:local
#   TOKEN_FILE         file with a token that may create organization runners
#                      (fine-grained PAT or app token with "Self-hosted runners: write")
#   MEMORY, CPUS       per-job limits passed to docker run, default 3g and 1.5
set -euo pipefail

: "${PRODUCT:?}" "${SLOT:?}" "${RUNNER_GROUP_ID:?}" "${TOKEN_FILE:?}"
ORG="${ORG:-lumina-w}"
IMAGE="${IMAGE:-lumina-w/image-runner:local}"
MEMORY="${MEMORY:-3g}"
CPUS="${CPUS:-1.5}"

while true; do
  name="img-${PRODUCT}-${SLOT}-$(date -u +%Y%m%d%H%M%S)"
  body=$(jq -nc --arg name "$name" --argjson group "$RUNNER_GROUP_ID" --arg product "$PRODUCT" \
    '{name: $name, runner_group_id: $group, labels: ["self-hosted", "image", $product], work_folder: "_work"}')
  # The token goes to curl on stdin (--config -), never on the command line,
  # where any user of the host could read it with ps.
  if ! jit=$(printf 'header = "Authorization: Bearer %s"\n' "$(cat "$TOKEN_FILE")" | curl -fsS -X POST --config - \
      -H "Accept: application/vnd.github+json" \
      -H "X-GitHub-Api-Version: 2022-11-28" \
      "https://api.github.com/orgs/${ORG}/actions/runners/generate-jitconfig" \
      -d "$body" | jq -er .encoded_jit_config); then
    echo "Could not get a JIT config for $name; retrying in 60 s."
    sleep 60
    continue
  fi
  echo "Starting $name"
  started=$(date +%s)
  status=0
  # The JIT config holds the runner's private key. "-e NAME" without a value
  # copies it from this process's environment, which other users of the host
  # cannot read; as an argument it would be visible to all of them in ps.
  export RUNNER_JITCONFIG="$jit"
  docker run --rm --name "$name" --runtime=sysbox-runc \
    --memory "$MEMORY" --cpus "$CPUS" --pids-limit 4096 \
    -e RUNNER_JITCONFIG "$IMAGE" || status=$?
  unset RUNNER_JITCONFIG
  # A container that fails at once (broken runtime, bad image) must not loop:
  # each turn registers a runner in the organization. A runner that exits 0
  # ran its job, however short, so the next one is registered right away.
  if [ "$status" -ne 0 ] && [ $(( $(date +%s) - started )) -lt 30 ]; then
    echo "$name exited with $status after less than 30 s; waiting 5 minutes before the next one."
    sleep 300
  fi
done
