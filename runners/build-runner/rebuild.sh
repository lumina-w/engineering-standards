#!/usr/bin/env bash
# Rebuilds the build runner image from the latest actions-runner release.
# Run by install.sh and weekly by build-runner-rebuild.timer. The listeners run
# the image by tag, so each slot starts its next job on the new image; running
# jobs are not touched. Old images are removed once no container uses them.
# It also empties the per-product pip and npm caches (CACHE=1), which caps
# their size at one week of downloads; a volume a running job uses is kept.
set -euo pipefail

IMAGE="${IMAGE:-lumina-w/build-runner:local}"
CONTEXT="${CONTEXT:-/opt/build-runner}"

docker build --pull -q -t "$IMAGE" "$CONTEXT"
docker image prune -f --filter label=org.lumina-w.build-runner=1
docker volume ls -q --filter name=build-runner- \
  | xargs -r -n1 docker volume rm >/dev/null 2>&1 || true
