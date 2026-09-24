#!/usr/bin/env bash
# Adaptador PreToolUse/Bash de Claude Code para `git push`.
# La regla vive en hooks/guard_push_chain.sh. Aquí se calcula, sin ejecutar el
# push, qué refs enviaría (mismo formato que stdin de pre-push) y se traduce
# el resultado (exit 1 = deny). Si no se puede saber qué empuja: ask.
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
lw_mentions "$LW_NET_PUSH" || exit 0
lw_prepare "git push"
lw_parse

# push_plan <dir> <args...>: deja en PLAN_REMOTE y PLAN_LINES lo que git
# pasaría a pre-push. Falla si el destino no se puede saber sin ejecutar.
push_plan() {
  local dir="$1"
  shift
  local all=0 del=0 remote="" repo_opt="" t cur up spec src dst lref lsha rsha b
  local pos=() specs=() lines=()
  while [ $# -gt 0 ]; do
    t="$1"
    shift
    case "$t" in
      --all | --branches) all=1 ;;
      --mirror) return 1 ;;
      -d | --delete) del=1 ;;
      --repo=*) repo_opt="${t#--repo=}" ;;
      --repo | -o | --push-option | --receive-pack | --exec)
        [ $# -gt 0 ] || break
        [ "$t" = --repo ] && repo_opt="$1"
        shift
        ;;
      --)
        pos+=("$@")
        break
        ;;
      -*) ;;
      *) pos+=("$t") ;;
    esac
  done

  cur="$(git -C "$dir" symbolic-ref --quiet --short HEAD 2>/dev/null)" || cur=""
  if [ ${#pos[@]} -gt 0 ]; then
    remote="${pos[0]}"
    specs=("${pos[@]:1}")
  else
    remote="$repo_opt"
  fi
  if [ -z "$remote" ]; then
    remote="$(git -C "$dir" config --get "branch.$cur.pushRemote" ||
      git -C "$dir" config --get remote.pushDefault ||
      git -C "$dir" config --get "branch.$cur.remote" ||
      echo origin)"
  fi
  case "$remote" in *'$'* | *'`'*) return 1 ;; esac
  PLAN_REMOTE="$remote"

  if [ ${#specs[@]} -eq 0 ]; then
    if [ "$all" = 1 ]; then
      while IFS= read -r b; do specs+=("$b"); done < <(git -C "$dir" for-each-ref --format='%(refname:short)' refs/heads/)
    elif [ -n "$cur" ]; then
      if up="$(git -C "$dir" rev-parse --abbrev-ref --symbolic-full-name "$cur@{push}" 2>/dev/null)"; then
        specs=("$cur:${up#*/}")
      else
        specs=("$cur")
      fi
    fi
  fi

  for spec in ${specs[@]+"${specs[@]}"}; do
    spec="${spec#+}"
    case "$spec" in *'$'* | *'`'* | *'*'*) return 1 ;; esac
    if [ "$del" = 1 ]; then
      src=""
      dst="$spec"
    elif [[ $spec == *:* ]]; then
      src="${spec%%:*}"
      dst="${spec#*:}"
    else
      src="$spec"
      dst="$spec"
      if [ "$src" = HEAD ]; then
        [ -n "$cur" ] || return 1
        dst="$cur"
      fi
    fi
    case "$dst" in
      refs/heads/*) dst="${dst#refs/heads/}" ;;
      refs/* | '') continue ;;
    esac
    # Un tag empujado por nombre no es una rama.
    if [ "$src" = "$dst" ] &&
      ! git -C "$dir" show-ref --verify --quiet "refs/heads/$src" &&
      git -C "$dir" show-ref --verify --quiet "refs/tags/$src"; then
      continue
    fi
    rsha="$(git -C "$dir" rev-parse --verify --quiet "refs/remotes/$remote/$dst")" || rsha="$LW_ZERO"
    if [ -z "$src" ]; then
      lines+=("(delete) $LW_ZERO refs/heads/$dst $rsha")
      continue
    fi
    lsha="$(git -C "$dir" rev-parse --verify --quiet "$src^{commit}")" || return 1
    if [ "$src" = HEAD ]; then
      lref="refs/heads/$cur"
      [ -n "$cur" ] || lref=HEAD
    elif git -C "$dir" show-ref --verify --quiet "refs/heads/$src"; then
      lref="refs/heads/$src"
    else
      lref="$src"
    fi
    lines+=("$lref $lsha refs/heads/$dst $rsha")
  done
  PLAN_LINES="$(printf '%s\n' ${lines[@]+"${lines[@]}"})"
}

found=0
for i in "${!LW_ACTION_KIND[@]}"; do
  [ "${LW_ACTION_KIND[i]}" = push ] || continue
  found=1
  dir="${LW_ACTION_DIR[i]}"
  if [ -z "$dir" ] || lw_moved_before "$i"; then
    lw_want_ask "No se puede determinar qué empuja este git push sin ejecutarlo; confirma que respeta dev -> stg -> main."
    continue
  fi
  lw_args "$i"
  if ! push_plan "$dir" ${LW_ARGV[@]+"${LW_ARGV[@]}"}; then
    lw_want_ask "No se puede saber qué refs empuja este git push sin ejecutarlo; confirma que respeta dev -> stg -> main."
    continue
  fi
  [ -n "$PLAN_LINES" ] || continue
  lw_run "$dir" 0 guard_push_chain.sh "$PLAN_REMOTE" <<<"$PLAN_LINES"
  lw_verdict $? "git push"
done

[ "$found" = 1 ] || lw_want_ask "El comando menciona git push pero no se pudo analizar; confirma que respeta dev -> stg -> main."
lw_finish
