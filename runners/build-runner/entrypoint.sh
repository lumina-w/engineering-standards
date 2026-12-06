#!/usr/bin/env bash
# Starts one just-in-time runner as the runner user. Input: the encoded JIT
# config in RUNNER_JITCONFIG, never an argument, where every user of the host
# could read it with ps. The container is removed after the job.
set -euo pipefail

: "${RUNNER_JITCONFIG:?RUNNER_JITCONFIG must hold the encoded JIT config}"
jitconfig="$RUNNER_JITCONFIG"
unset RUNNER_JITCONFIG

cd /home/runner
# The runner reads ACTIONS_RUNNER_INPUT_JITCONFIG like --jitconfig and removes
# it from its environment, so job steps do not inherit it.
export ACTIONS_RUNNER_INPUT_JITCONFIG="$jitconfig"
exec ./run.sh
