#!/usr/bin/env bash
# Claude Code PreToolUse/Bash adapter for `git push`.
# The rule lives in hooks/guard_push_chain.sh. This computes, without running
# the push, which refs it would send (same format as pre-push stdin) and
# translates the result (exit 1 = deny). If what it pushes cannot be known: ask.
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

# push_plan <dir> <args...>: sets PLAN_REMOTE and PLAN_LINES to what git
# would pass to pre-push. Fails if the target cannot be known without running.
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
    # A tag pushed by name is not a branch.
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
    lw_want_ask "Cannot tell what this git push sends without running it; confirm it follows dev -> stg -> main."
    continue
  fi
  lw_args "$i"
  if ! push_plan "$dir" ${LW_ARGV[@]+"${LW_ARGV[@]}"}; then
    lw_want_ask "Cannot tell which refs this git push sends without running it; confirm it follows dev -> stg -> main."
    continue
  fi
  [ -n "$PLAN_LINES" ] || continue
  lw_run "$dir" 0 guard_push_chain.sh "$PLAN_REMOTE" <<<"$PLAN_LINES"
  lw_verdict $? "git push"
done

[ "$found" = 1 ] || lw_want_ask "The command mentions git push but could not be parsed; confirm it follows dev -> stg -> main."
lw_finish
