#!/usr/bin/env bash
# Adaptador PreToolUse/Bash de Claude Code para `git commit`.
# La regla vive en hooks/guard_protected_commit.sh; aquí solo se ubica el repo
# donde cae el commit y se traduce el resultado (exit 1 = deny).
set -uo pipefail

p="${BASH_SOURCE[0]}"
while [ -L "$p" ]; do
  t="$(readlink "$p")"
  case "$t" in /*) p="$t" ;; *) p="$(dirname "$p")/$t" ;; esac
done
LW_SELF_DIR="$(cd "$(dirname "$p")" && pwd -P)"
# shellcheck source=lib/common.sh
. "$LW_SELF_DIR/lib/common.sh"

lw_read_input
lw_mentions "$LW_NET_COMMIT" || exit 0
lw_prepare "git commit"
lw_parse

found=0
for i in "${!LW_ACTION_KIND[@]}"; do
  [ "${LW_ACTION_KIND[i]}" = commit ] || continue
  found=1
  dir="${LW_ACTION_DIR[i]}"
  conf="${LW_ACTION_CONF[i]}"
  if [ -z "$dir" ] || lw_moved_before "$i"; then
    lw_want_ask "No se puede determinar en qué rama cae este git commit sin ejecutarlo. Confirma que no es dev, stg ni main."
    continue
  fi
  lw_run "$dir" "$conf" guard_protected_commit.sh
  lw_verdict $? "git commit"
  [ "$conf" != 1 ] || lw_want_ask "$LW_CONF_ASK"
done

[ "$found" = 1 ] || lw_want_ask "El comando menciona git commit pero no se pudo analizar. Confirma que la rama no es dev, stg ni main."
lw_finish
