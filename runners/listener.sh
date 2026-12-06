#!/usr/bin/env bash
# One slot of an ephemeral runner: keeps exactly one idle just-in-time runner
# registered in its group, runs it for one job in a --rm container, then
# registers the next one. Shared by the image runner (Docker inside sysbox,
# heavy jobs) and the build runner (light jobs, no Docker).
#
# Configuration (environment, from the systemd unit):
#   KIND               image or build, default image
#   PRODUCT            product slug, or the slug of a shared pool (web)
#   SLOT               slot number, e.g. 1
#   RUNNER_GROUP_ID    id of the group <product>-build
#   ORG                organization, default lumina-w
#   IMAGE              runner image, default lumina-w/<kind>-runner:local
#   TOKEN_FILE         file with a token that may create organization runners
#                      (fine-grained PAT or app token with "Self-hosted runners: write")
#   MEMORY, CPUS       per-job limits passed to docker run
#                      (image: 3g and 1.5, build: 512m and 0.5)
#   CACHE              1 keeps per-product caches between jobs (image: the
#                      slot's inner /var/lib/docker; build: pip and npm). 0 for
#                      a shared pool, whose products must never share a cache.
#   CACHE_KEEP         image only: build cache kept per slot, default 10gb
set -euo pipefail

: "${PRODUCT:?}" "${SLOT:?}" "${RUNNER_GROUP_ID:?}" "${TOKEN_FILE:?}"
KIND="${KIND:-image}"
ORG="${ORG:-lumina-w}"
CACHE="${CACHE:-0}"
case "$KIND" in
  image)
    IMAGE="${IMAGE:-lumina-w/image-runner:local}"
    MEMORY="${MEMORY:-3g}"
    CPUS="${CPUS:-1.5}"
    prefix=img
    run_args=(--runtime=sysbox-runc --pids-limit 4096)
    if [ "$CACHE" = 1 ]; then
      # One volume per slot: a slot runs one job at a time, and two containers
      # must never share an inner /var/lib/docker.
      run_args+=(-v "image-runner-${PRODUCT}-${SLOT}-docker:/var/lib/docker"
                 -e "CACHE_KEEP=${CACHE_KEEP:-10gb}")
    fi
    ;;
  build)
    IMAGE="${IMAGE:-lumina-w/build-runner:local}"
    MEMORY="${MEMORY:-512m}"
    CPUS="${CPUS:-0.5}"
    prefix=jit
    run_args=(--cap-drop ALL --security-opt no-new-privileges --pids-limit 1024)
    if [ "$CACHE" = 1 ]; then
      run_args+=(-v "build-runner-${PRODUCT}-pip:/home/runner/.cache/pip"
                 -v "build-runner-${PRODUCT}-npm:/home/runner/.npm")
    fi
    ;;
  *) echo "KIND must be image or build, got $KIND" >&2; exit 2 ;;
esac

while true; do
  name="${prefix}-${PRODUCT}-${SLOT}-$(date -u +%Y%m%d%H%M%S)"
  body=$(jq -nc --arg name "$name" --argjson group "$RUNNER_GROUP_ID" --arg kind "$KIND" --arg product "$PRODUCT" \
    '{name: $name, runner_group_id: $group, labels: ["self-hosted", $kind, $product], work_folder: "_work"}')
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
  docker run --rm --name "$name" --memory "$MEMORY" --cpus "$CPUS" \
    "${run_args[@]}" -e RUNNER_JITCONFIG "$IMAGE" || status=$?
  unset RUNNER_JITCONFIG
  # A container that fails at once (broken runtime, bad image) must not loop:
  # each turn registers a runner in the organization. A runner that exits 0
  # ran its job, however short, so the next one is registered right away.
  if [ "$status" -ne 0 ] && [ $(( $(date +%s) - started )) -lt 30 ]; then
    echo "$name exited with $status after less than 30 s; waiting 5 minutes before the next one."
    sleep 300
  fi
done
