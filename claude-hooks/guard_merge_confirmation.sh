#!/usr/bin/env bash
# Adaptador PreToolUse/Bash de Claude Code para `git merge` y `gh pr merge`.
# La regla vive en hooks/guard_merge_confirmation.sh (cadena de ramas y
# LUMINA_MERGE_CONFIRMED=1).
#
# Si el script falla: deny. Si pasa, es porque el propio comando fijó
# LUMINA_MERGE_CONFIRMED=1, y un agente no puede confirmar su propio merge:
# ask, para que la confirmación la dé una persona.
# gh pr merge solo pasa por la confirmación; su rama base la valida
# validate-pr-base.yml en CI.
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
lw_mentions "$LW_NET_MERGE" || lw_mentions "$LW_NET_GH_MERGE" || exit 0
lw_prepare "merge"
lw_parse

# merge_plan <dir> <args...>: deja en PLAN_MODE (skip|continue|check) y
# PLAN_SOURCES lo que el merge integraría. Falla si algo no se puede resolver.
merge_plan() {
  local dir="$1" skip_next=0 a
  shift
  PLAN_MODE=check
  PLAN_SOURCES=()
  for a in "$@"; do
    if [ "$skip_next" = 1 ]; then
      skip_next=0
      continue
    fi
    case "$a" in
      --abort | --quit) PLAN_MODE=skip ;;
      --continue) PLAN_MODE=continue ;;
      -m | -F | -s | -X | --message | --file | --strategy | --strategy-option | --into-name) skip_next=1 ;;
      -*) ;;
      *) PLAN_SOURCES+=("$a") ;;
    esac
  done
  [ "$PLAN_MODE" = check ] || return 0
  if [ ${#PLAN_SOURCES[@]} -eq 0 ]; then
    git -C "$dir" rev-parse --verify --quiet '@{upstream}' >/dev/null && PLAN_SOURCES=('@{upstream}')
    return 0
  fi
  for a in "${PLAN_SOURCES[@]}"; do
    git -C "$dir" rev-parse --verify --quiet "$a^{commit}" >/dev/null || return 1
  done
}

found=0
for i in "${!LW_ACTION_KIND[@]}"; do
  kind="${LW_ACTION_KIND[i]}"
  dir="${LW_ACTION_DIR[i]}"
  conf="${LW_ACTION_CONF[i]}"
  case "$kind" in
    ghmerge)
      found=1
      lw_run "${dir:-$LW_CWD}" "$conf" guard_merge_confirmation.sh --confirm-only
      ;;
    merge)
      found=1
      if [ -z "$dir" ] || lw_moved_before "$i"; then
        lw_want_ask "No se puede determinar en qué rama corre este git merge sin ejecutarlo; confírmalo a mano."
        continue
      fi
      lw_args "$i"
      if ! merge_plan "$dir" ${LW_ARGV[@]+"${LW_ARGV[@]}"}; then
        lw_want_ask "No se puede resolver qué integra este git merge; confírmalo a mano."
        continue
      fi
      case "$PLAN_MODE" in
        skip) continue ;;
        continue) lw_run "$dir" "$conf" guard_merge_confirmation.sh ;;
        *)
          if [ ${#PLAN_SOURCES[@]} -gt 0 ]; then
            lw_run "$dir" "$conf" guard_merge_confirmation.sh "${PLAN_SOURCES[@]}"
          else
            lw_run "$dir" "$conf" guard_merge_confirmation.sh --confirm-only
          fi
          ;;
      esac
      ;;
    *) continue ;;
  esac
  rc=$?
  lw_verdict "$rc" "$kind"
  lw_want_ask "$LW_CONF_ASK"
done

[ "$found" = 1 ] || lw_want_ask "El comando menciona un merge pero no se pudo analizar; confírmalo a mano."
lw_finish
