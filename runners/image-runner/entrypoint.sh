#!/usr/bin/env bash
# Starts the container's own Docker engine, then one just-in-time runner.
# Argument: the encoded JIT config. The container is removed after the job.
set -euo pipefail

jitconfig="${1:?usage: image-runner-entrypoint <encoded-jit-config>}"

dockerd >/var/log/dockerd.log 2>&1 &
for _ in $(seq 1 60); do
  docker info >/dev/null 2>&1 && break
  sleep 1
done
docker info >/dev/null 2>&1 || { echo "dockerd did not start"; cat /var/log/dockerd.log; exit 1; }

cd /home/runner
exec runuser -u runner -- env HOME=/home/runner ./run.sh --jitconfig "$jitconfig"
