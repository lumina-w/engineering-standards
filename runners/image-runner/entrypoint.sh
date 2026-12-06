#!/usr/bin/env bash
# Starts the container's own Docker engine, then one just-in-time runner.
# Input: the encoded JIT config in RUNNER_JITCONFIG, never an argument, where
# every user of the host could read it with ps. The container is removed after
# the job; with CACHE_KEEP set, its /var/lib/docker is a per-slot volume that
# keeps images and build cache for the next job.
set -euo pipefail

: "${RUNNER_JITCONFIG:?RUNNER_JITCONFIG must hold the encoded JIT config}"
jitconfig="$RUNNER_JITCONFIG"
unset RUNNER_JITCONFIG

dockerd >/var/log/dockerd.log 2>&1 &
for _ in $(seq 1 60); do
  docker info >/dev/null 2>&1 && break
  sleep 1
done
docker info >/dev/null 2>&1 || { echo "dockerd did not start"; cat /var/log/dockerd.log; exit 1; }

# With a per-slot /var/lib/docker volume (CACHE=1 in the listener), images and
# build cache survive between jobs. Cap them before each job so the volume
# cannot grow without bound.
if [ -n "${CACHE_KEEP:-}" ]; then
  docker image prune -af --filter until=168h >/dev/null || true
  docker builder prune -f --keep-storage "$CACHE_KEEP" >/dev/null || true
fi

cd /home/runner
# The runner reads ACTIONS_RUNNER_INPUT_JITCONFIG like --jitconfig and removes
# it from its environment, so job steps do not inherit it.
export ACTIONS_RUNNER_INPUT_JITCONFIG="$jitconfig"
exec runuser -u runner -- env HOME=/home/runner ./run.sh
