#!/usr/bin/env bash
# guard_push_chain.sh: hook pre-push de git.
# Cadena de promoción: dev acepta cualquier rama, stg solo desde dev y main
# solo desde stg.
#
# Push: el origen debe ser la rama requerida (dev:stg, stg:main). Si se empuja
# la misma rama (stg:stg, main:main), todo commit nuevo que no sea de merge debe
# existir ya en la rama requerida, local o remota. Borrar stg o main se bloquea.
# Merge (--merge): lo que se mergea debe existir ya en la rama requerida.
#
# Como hook: git pasa <remoto> <url> y por stdin una línea por ref:
#   <ref local> <sha local> <ref remota> <sha remota>
# Standalone:
#   guard_push_chain.sh <remoto> [<url>] < refs         mismo formato del hook
#   guard_push_chain.sh --merge <rama-destino> <rev>...  valida un merge
# exit 0 permite, exit 1 bloquea.

set -u

required_source() {
  case "$1" in
    stg) echo dev ;;
    main) echo stg ;;
    *) return 1 ;;
  esac
}

fail() {
  echo "[guard_push_chain] $1" >&2
  shift
  local line
  for line in "$@"; do echo "  $line" >&2; done
}

# Refs locales y remotas (refs/remotes/<remoto>/<rama>) de una rama.
branch_refs() {
  git for-each-ref --format='%(refname)' "refs/heads/$1" "refs/remotes/" |
    grep -E "^refs/heads/$1\$|^refs/remotes/[^/]+/$1\$"
}

# foreign_commits <sha> <rama-requerida> [<excluir>...]: commits (no merge)
# alcanzables desde <sha> que no están en la rama requerida ni en lo excluido.
foreign_commits() {
  local tip="$1" src="$2"
  shift 2
  local src_refs
  src_refs="$(branch_refs "$src")" || return 2
  # shellcheck disable=SC2086
  git rev-list --no-merges "$tip" --not "$@" $src_refs
}

report_foreign() {
  local action="$1" target="$2" src="$3" label="$4" foreign="$5"
  local count
  count="$(printf '%s\n' "$foreign" | wc -l | tr -d ' ')"
  fail "$action rechazado: $target solo acepta cambios que ya estén en $src." \
    "Origen: $label -> destino: $target" \
    "$count commit(s) no están en $src:"
  printf '%s\n' "$foreign" | head -5 | xargs git log --no-walk --format='    %h %s' >&2
  echo "  Integra primero en $src (PR contra $src) y promueve desde ahí." >&2
}

check_merge() {
  local target="$1"
  shift
  local src rev sha foreign rc status=0
  src="$(required_source "$target")" || return 0
  if [ -z "$(branch_refs "$src")" ]; then
    fail "Merge rechazado: $target solo acepta merges desde $src y no existe la rama $src."
    return 1
  fi
  for rev in "$@"; do
    if ! sha="$(git rev-parse --verify --quiet "$rev^{commit}")"; then
      fail "Merge rechazado: no se pudo resolver '$rev'."
      status=1
      continue
    fi
    foreign="$(foreign_commits "$sha" "$src" HEAD)"
    rc=$?
    if [ "$rc" -ne 0 ]; then
      fail "Merge rechazado: no se pudo analizar '$rev'."
      status=1
    elif [ -n "$foreign" ]; then
      report_foreign "Merge" "$target" "$src" "$rev" "$foreign"
      status=1
    fi
  done
  return "$status"
}

check_push() {
  local remote="${1:-}"
  local zero_re='^0+$'
  local lref lsha rref rsha target src label foreign status=0
  while read -r lref lsha rref rsha; do
    [ -n "$lref" ] || continue
    case "$rref" in
      refs/heads/*) target="${rref#refs/heads/}" ;;
      *) continue ;;
    esac
    src="$(required_source "$target")" || continue
    label="${lref#refs/heads/}"
    # `git push <remoto> HEAD:<rama>` llega como HEAD: es la rama actual.
    if [ "$label" = HEAD ]; then
      label="$(git symbolic-ref --quiet --short HEAD 2>/dev/null)" || label=HEAD
    fi

    if [[ $lsha =~ $zero_re ]]; then
      fail "Push rechazado: borrar $target no está permitido."
      status=1
      continue
    fi
    [ "$label" = "$src" ] && continue

    if [ "$label" != "$target" ]; then
      fail "Push rechazado: $target solo recibe push desde $src." \
        "Origen: $label -> destino: $target" \
        "Integra primero en $src y promueve con: git push <remoto> $src:$target"
      status=1
      continue
    fi

    # Misma rama (stg:stg, main:main): se permite si no trae nada ajeno a $src.
    local exclude=()
    if ! [[ $rsha =~ $zero_re ]] && git cat-file -e "$rsha^{commit}" 2>/dev/null; then
      exclude=("$rsha")
    elif [ -n "$remote" ] && git rev-parse --verify --quiet "refs/remotes/$remote/$target" >/dev/null; then
      exclude=("refs/remotes/$remote/$target")
    fi
    if [ -z "$(branch_refs "$src")" ]; then
      fail "Push rechazado: $target solo recibe push desde $src y no existe la rama $src."
      status=1
      continue
    fi
    if ! foreign="$(foreign_commits "$lsha" "$src" ${exclude[@]+"${exclude[@]}"})"; then
      fail "Push rechazado: no se pudo analizar $label."
      status=1
    elif [ -n "$foreign" ]; then
      report_foreign "Push" "$target" "$src" "$label" "$foreign"
      status=1
    fi
  done
  return "$status"
}

if [ "${1:-}" = "--merge" ]; then
  [ $# -ge 3 ] || { fail "Uso: guard_push_chain.sh --merge <rama-destino> <rev>..."; exit 1; }
  target="$2"
  shift 2
  check_merge "$target" "$@"
  exit $?
fi

check_push "${1:-}"
exit $?
