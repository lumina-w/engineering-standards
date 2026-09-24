#!/usr/bin/env bash
# guard_protected_commit.sh: hook pre-commit de git.
# Bloquea el commit directo en dev, stg y main. Concluir un merge con
# conflictos (existe MERGE_HEAD) no es un commit directo: se delega en
# guard_merge_confirmation.sh.
#
# Standalone: correr dentro del repo. exit 0 permite, exit 1 bloquea.

set -u

PROTECTED='dev stg main'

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

git rev-parse --git-dir >/dev/null 2>&1 || exit 0

if [ -f "$(git rev-parse --git-path MERGE_HEAD)" ]; then
  exec "$(self_dir)/guard_merge_confirmation.sh"
fi

# symbolic-ref resuelve la rama también antes del primer commit; con HEAD
# suelto el commit no cae en ninguna rama.
branch="$(git symbolic-ref --quiet --short HEAD 2>/dev/null)" || exit 0

for p in $PROTECTED; do
  if [ "$branch" = "$p" ]; then
    {
      echo "[guard_protected_commit] Commit rechazado: '$branch' no admite commits directos."
      echo "  Crea una rama desde dev (git switch -c <tipo>/<descripcion> dev) y abre un PR."
    } >&2
    exit 1
  fi
done

exit 0
