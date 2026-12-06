#!/usr/bin/env bash
# Rebuilds the image runner image from the latest actions-runner release.
# Run by install.sh and weekly by image-runner-rebuild.timer. The listeners run
# the image by tag, so each slot starts its next job on the new image; running
# jobs are not touched. Old images are removed once no container uses them.
set -euo pipefail

IMAGE="${IMAGE:-lumina-w/image-runner:local}"
CONTEXT="${CONTEXT:-/opt/image-runner}"

docker build --pull -q -t "$IMAGE" "$CONTEXT"
docker image prune -f --filter label=org.lumina-w.image-runner=1
