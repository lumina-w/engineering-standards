#!/usr/bin/env bash
# guard_merge_confirmation.sh: hook pre-merge-commit de git.
# Todo merge se bloquea salvo que el entorno tenga LUMINA_MERGE_CONFIRMED=1.
# Antes valida la cadena de ramas con guard_push_chain.sh --merge (stg solo
# desde dev, main solo desde stg); la confirmación no levanta esa regla.
#
# Origen del merge, en orden: argumentos, MERGE_HEAD (merge con conflictos que
# se concluye con git commit), GIT_REFLOG_ACTION (git merge) y FETCH_HEAD
# (git pull). pre-merge-commit no ve MERGE_HEAD, por eso los dos últimos.
#
# Standalone:
#   guard_merge_confirmation.sh                  detecta el origen como arriba
#   guard_merge_confirmation.sh <rev>...         valida mergear <rev> en la rama actual
#   guard_merge_confirmation.sh --confirm-only   solo verifica la confirmación
# exit 0 permite, exit 1 bloquea.

set -u

self_dir() {
  local p="${BASH_SOURCE[0]}" t
  while [ -L "$p" ]; do
    t="$(readlink "$p")"
    case "$t" in
      /*) p="$t" ;;
      *) p="$(dirname "$p")/$t" ;;
    esac
  done
  cd "$(dirname "$p")" && pwd -P
}

detect_sources() {
  local f
  f="$(git rev-parse --git-path MERGE_HEAD 2>/dev/null)"
  if [ -f "$f" ]; then
    cat "$f"
    return
  fi
  case "${GIT_REFLOG_ACTION:-}" in
    'merge '*)
      printf '%s\n' ${GIT_REFLOG_ACTION#merge }
      return
      ;;
    pull*)
      # Líneas sin "not-for-merge" en el segundo campo son las que se mergean.
      f="$(git rev-parse --git-path FETCH_HEAD 2>/dev/null)"
      [ -f "$f" ] && awk -F '\t' '$2 == "" { print $1 }' "$f"
      ;;
  esac
}

confirm_only=0
if [ "${1:-}" = "--confirm-only" ]; then
  confirm_only=1
  shift
fi

if [ "$confirm_only" -eq 0 ] && git rev-parse --git-dir >/dev/null 2>&1; then
  sources=("$@")
  if [ ${#sources[@]} -eq 0 ]; then
    while IFS= read -r s; do
      [ -n "$s" ] && sources+=("$s")
    done < <(detect_sources)
  fi
  target="$(git symbolic-ref --quiet --short HEAD 2>/dev/null)" || target=""
  if [ -n "$target" ] && [ ${#sources[@]} -gt 0 ]; then
    "$(self_dir)/guard_push_chain.sh" --merge "$target" "${sources[@]}" || exit 1
  fi
fi

if [ "${LUMINA_MERGE_CONFIRMED:-}" != "1" ]; then
  {
    echo "[guard_merge_confirmation] Merge bloqueado: requiere confirmación explícita."
    echo "  Si una persona lo confirmó, repite el comando con LUMINA_MERGE_CONFIRMED=1, por ejemplo:"
    echo "    LUMINA_MERGE_CONFIRMED=1 git merge <rama>"
  } >&2
  exit 1
fi

exit 0
