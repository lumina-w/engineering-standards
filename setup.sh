#!/usr/bin/env bash
# setup.sh: installs the @lumina-w/dev-standards guards in a consumer repo.
#
# Usage, from the consumer repo:
#   bash node_modules/@lumina-w/dev-standards/setup.sh [--manager=auto|none|lefthook|husky] [--claude]
#
# Layer 1, git hooks (commit-msg, pre-commit, pre-push, pre-merge-commit):
#   none      symlinks each guard into the git hooks directory. If the event
#             already has its own hook, the forwarding block is inserted at the
#             top instead of replacing it.
#   lefthook  generates lefthook-lumina.yml and adds it to the config `extends`.
#   husky     inserts the forwarding block at the top of .husky/<event>
#             (creates the file if missing).
# Layer 2, Claude Code: if .claude/ exists (or with --claude), copies the
#   Claude Code hooks into .claude/standards/ (committed, so they run in every
#   clone, worktree and cloud session) and registers them in the committed
#   .claude/settings.json (needs jq; without it, registration is manual with
#   claude-hooks/settings.json as the reference).
# Idempotent: running it again duplicates nothing.

set -euo pipefail
shopt -u patsub_replacement 2>/dev/null || true

EVENTS='commit-msg pre-commit pre-push pre-merge-commit'
MARK_BEGIN='# >>> @lumina-w/dev-standards >>>'
LEFTHOOK_FRAGMENT=lefthook-lumina.yml

script_for() {
  case "$1" in
    commit-msg) echo guard_commit_format.sh ;;
    pre-commit) echo guard_protected_commit.sh ;;
    pre-push) echo guard_push_chain.sh ;;
    pre-merge-commit) echo guard_merge_confirmation.sh ;;
  esac
}

say() { printf '  %s\n' "$*"; }
warn() { printf '[setup] Warning: %s\n' "$*" >&2; }
die() {
  printf '[setup] %s\n' "$*" >&2
  exit 1
}

manager=auto
want_claude=0
for arg in "$@"; do
  case "$arg" in
    --manager=*) manager="${arg#--manager=}" ;;
    --claude) want_claude=1 ;;
    -h | --help)
      sed -n '2,18p' "${BASH_SOURCE[0]}"
      exit 0
      ;;
    *) die "Unknown option: $arg" ;;
  esac
done
case "$manager" in
  auto | none | lefthook | husky) ;;
  *) die "--manager must be auto, none, lefthook or husky." ;;
esac

pkg_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
repo_root="$(git rev-parse --show-toplevel 2>/dev/null)" || die "Run setup.sh inside the consumer repo."
repo_root="$(cd "$repo_root" && pwd -P)"
cd "$repo_root"

# Package path as the hooks see it: git, lefthook and Husky run them from the
# repo root, so it is relative when the package is inside the repo.
if [ -d node_modules/@lumina-w/dev-standards ] &&
  [ "$(cd node_modules/@lumina-w/dev-standards && pwd -P)" = "$pkg_dir" ]; then
  pkg_ref=node_modules/@lumina-w/dev-standards
elif [ "${pkg_dir#"$repo_root"/}" != "$pkg_dir" ]; then
  pkg_ref="${pkg_dir#"$repo_root"/}"
else
  pkg_ref="$pkg_dir"
  warn "the package is outside the repo; using the absolute path $pkg_dir."
fi

# link_target <link-dir> <target>: target for `ln -s`, relative when both are
# inside the repo.
link_target() {
  local dir="$1" target="$2" up="" part
  case "$target" in /*)
    printf '%s' "$target"
    return
    ;;
  esac
  case "$dir" in /* | *..*)
    printf '%s/%s' "$repo_root" "$target"
    return
    ;;
  esac
  local IFS=/
  for part in $dir; do
    # A relative symlink target climbs out of the link's directory: the one
    # place the path standard allows two dots (allow-parent-path).
    if [ -n "$part" ] && [ "$part" != . ]; then up="../$up"; fi # allow-parent-path
  done
  printf '%s%s' "$up" "$target"
}

# Real path (one level) the symlink $1 points to.
resolve_link() {
  local t
  t="$(readlink "$1")"
  case "$t" in /*) ;; *) t="$(dirname "$1")/$t" ;; esac
  (cd "$(dirname "$t")" 2>/dev/null && printf '%s/%s' "$(pwd -P)" "$(basename "$t")")
}

is_our_link() {
  [ -L "$1" ] && { [ "$(readlink "$1")" = "$2" ] || [ "$(resolve_link "$1")" = "$3" ]; }
}

render_block() {
  local content
  content="$(cat "$pkg_dir/husky-templates/$1")"
  printf '%s\n' "${content//__LUMINA_HOOKS__/$pkg_ref/hooks}"
}

# Inserts the forwarding block at the top of an existing hook (after the
# shebang and the Husky v8 husky.sh line), so it runs first and gets stdin.
insert_block() {
  local file="$1" event="$2" first second skip=0 tmp
  if grep -qF "$MARK_BEGIN" "$file"; then
    say "$file: forwarding block already present"
    return
  fi
  first="$(head -n 1 "$file")"
  case "$first" in
    '#!'*sh*) skip=1 ;;
    '#!'*)
      say "$file: not a shell script ($first); add the contents of husky-templates/$event by hand."
      return
      ;;
  esac
  second="$(sed -n "$((skip + 1))p" "$file")"
  case "$second" in *'_/husky.sh'*) skip=$((skip + 1)) ;; esac
  tmp="$(mktemp)"
  {
    [ "$skip" -eq 0 ] || head -n "$skip" "$file"
    render_block "$event"
    tail -n +"$((skip + 1))" "$file"
  } >"$tmp"
  cat "$tmp" >"$file"
  rm -f "$tmp"
  say "$file: forwarding block inserted at the top"
}

detect_manager() {
  local husky=0 lefthook=0 c
  [ -d .husky ] && husky=1
  for c in lefthook.yml lefthook.yaml .lefthook.yml .lefthook.yaml \
    lefthook.toml lefthook.json .lefthook.toml .lefthook.json; do
    [ -f "$c" ] && lefthook=1
  done
  if [ "$husky" = 1 ] && [ "$lefthook" = 1 ]; then
    die "Both Husky and lefthook are present; choose one with --manager=husky or --manager=lefthook."
  fi
  if [ "$husky" = 1 ]; then
    echo husky
  elif [ "$lefthook" = 1 ]; then
    echo lefthook
  else
    echo none
  fi
}

install_native() {
  local hooks_dir event script dest target
  hooks_dir="$(git rev-parse --git-path hooks)"
  mkdir -p "$hooks_dir"
  echo "Layer 1, no manager: $hooks_dir"
  for event in $EVENTS; do
    script="$(script_for "$event")"
    dest="$hooks_dir/$event"
    target="$(link_target "$hooks_dir" "$pkg_ref/hooks/$script")"
    if is_our_link "$dest" "$target" "$pkg_dir/hooks/$script"; then
      say "$event: already installed"
    elif [ -L "$dest" ]; then
      say "$event: foreign symlink ($(readlink "$dest")); left untouched. Add husky-templates/$event by hand."
    elif [ -e "$dest" ]; then
      insert_block "$dest" "$event"
    else
      ln -s "$target" "$dest"
      say "$event -> $target"
    fi
  done
}

install_husky() {
  local event dest
  echo "Layer 1, Husky: .husky/"
  case "$(git config --get core.hooksPath || true)" in
    *.husky*) ;;
    *) warn "core.hooksPath does not point to .husky; Husky does not look active (npm install or npx husky)." ;;
  esac
  for event in $EVENTS; do
    dest=".husky/$event"
    if [ -f "$dest" ]; then
      insert_block "$dest" "$event"
    else
      render_block "$event" >"$dest"
      chmod +x "$dest"
      say "$dest: created with the forwarding block"
    fi
  done
}

install_lefthook() {
  local config="" c ind h="$pkg_ref/hooks" tmp lh=""
  for c in lefthook.yml lefthook.yaml .lefthook.yml .lefthook.yaml; do
    if [ -f "$c" ]; then
      config="$c"
      break
    fi
  done
  [ -n "$config" ] || die "Only YAML lefthook config is supported (lefthook.yml)."
  echo "Layer 1, lefthook: $config"

  # lefthook skips pre-commit jobs when nothing is staged; the branch guard is
  # repeated under commit-msg to cover `git commit --allow-empty`.
  cat >"$LEFTHOOK_FRAGMENT" <<EOF
# Generated by @lumina-w/dev-standards (setup.sh); regenerated on every run.
commit-msg:
  commands:
    lumina-commit-format:
      run: '"$h/guard_commit_format.sh" {1}'
    lumina-protected-commit:
      run: '"$h/guard_protected_commit.sh"'
pre-commit:
  commands:
    lumina-protected-commit:
      run: '"$h/guard_protected_commit.sh"'
pre-push:
  commands:
    lumina-push-chain:
      run: '"$h/guard_push_chain.sh" {1} {2}'
      use_stdin: true
pre-merge-commit:
  commands:
    lumina-merge-confirmation:
      run: '"$h/guard_merge_confirmation.sh"'
EOF
  say "$LEFTHOOK_FRAGMENT: generated"

  if grep -qE "^[[:space:]]*-[[:space:]]*['\"]?$LEFTHOOK_FRAGMENT['\"]?[[:space:]]*\$" "$config"; then
    say "$config: extends already includes $LEFTHOOK_FRAGMENT"
  elif grep -qE '^extends:[[:space:]]*$' "$config"; then
    ind="$(awk '/^extends:[[:space:]]*$/ { if ((getline nxt) > 0 && nxt ~ /^[[:space:]]*-/) { match(nxt, /^[[:space:]]*/); print substr(nxt, 1, RLENGTH) } else print "  "; exit }' "$config")"
    tmp="$(mktemp)"
    awk -v item="$ind- $LEFTHOOK_FRAGMENT" '{ print } /^extends:[[:space:]]*$/ && !done { print item; done = 1 }' "$config" >"$tmp"
    cat "$tmp" >"$config"
    rm -f "$tmp"
    say "$config: $LEFTHOOK_FRAGMENT added to extends"
  elif grep -qE '^extends:' "$config"; then
    die "extends in $config uses the inline format; add $LEFTHOOK_FRAGMENT by hand."
  else
    printf '\nextends:\n  - %s\n' "$LEFTHOOK_FRAGMENT" >>"$config"
    say "$config: extends created with $LEFTHOOK_FRAGMENT"
  fi

  if [ -x node_modules/.bin/lefthook ]; then
    lh=node_modules/.bin/lefthook
  elif command -v lefthook >/dev/null 2>&1; then
    lh=lefthook
  fi
  if [ -n "$lh" ] && "$lh" install >/dev/null 2>&1; then
    say "lefthook install: events synced"
  else
    say "Run 'lefthook install' to activate the new events."
  fi
}

# Files of the package a repo carries in .claude/standards/, committed, so the
# Claude Code hooks run in every clone, worktree and cloud session without an
# install. The release upgrade PR refreshes them (propagate-release.yml).
VENDORED='claude-hooks/guard_protected_commit.sh claude-hooks/guard_branch_scoped_git.sh
  claude-hooks/guard_merge_confirmation.sh claude-hooks/guard_container_only.sh
  claude-hooks/guard_no_em_dash.sh claude-hooks/guard_reply_em_dash.sh
  claude-hooks/inject_agent_standard.sh claude-hooks/lib/common.sh claude-hooks/lib/tokenize.jq
  hooks/guard_protected_commit.sh hooks/guard_merge_confirmation.sh hooks/guard_push_chain.sh
  hooks/guard_commit_format.sh hooks/guard_no_em_dash.sh rules/commit-format.env rules/flow.json'
VENDOR_DIR=.claude/standards
# Hooks earlier versions linked into .claude/hooks/ (git-ignored symlinks).
LEGACY_LINKS='guard_protected_commit.sh guard_branch_scoped_git.sh guard_merge_confirmation.sh'

install_claude() {
  local f
  if [ ! -d .claude ] && [ "$want_claude" != 1 ]; then
    echo "Layer 2, Claude Code: no .claude/; skipped (use --claude to create it)."
    return
  fi
  echo "Layer 2, Claude Code: $VENDOR_DIR/ (commit it)"
  for f in $VENDORED; do
    mkdir -p "$VENDOR_DIR/$(dirname "$f")"
    if [ ! -f "$VENDOR_DIR/$f" ] || ! cmp -s "$pkg_dir/$f" "$VENDOR_DIR/$f"; then
      cp "$pkg_dir/$f" "$VENDOR_DIR/$f"
      say "$f: copied"
    fi
    case "$f" in *.sh) chmod +x "$VENDOR_DIR/$f" ;; esac
  done
  printf 'Generated by @lumina-w/dev-standards %s setup.sh. Do not edit: the release upgrade PR replaces these files.\n' \
    "$(jq -r .version "$pkg_dir/package.json" 2>/dev/null || echo unknown)" >"$VENDOR_DIR/README"
  for f in $LEGACY_LINKS; do
    if [ -L ".claude/hooks/$f" ]; then
      rm -f ".claude/hooks/$f"
      say ".claude/hooks/$f: old link removed (the hook now runs from $VENDOR_DIR/)"
    fi
  done
  rmdir .claude/hooks 2>/dev/null || true
  register_claude_hooks
}

# Adds the layer 2 hooks of claude-hooks/settings.json to the committed
# .claude/settings.json, keeping everything else in it. A hook whose command is
# already there is not added again.
register_claude_hooks() {
  local settings=.claude/settings.json ref="$pkg_dir/claude-hooks/settings.json" tmp
  if ! command -v jq >/dev/null 2>&1; then
    say "jq is missing: register the hooks in $settings by hand (reference: $pkg_ref/claude-hooks/settings.json)."
    return
  fi
  if [ -e "$settings" ] && ! jq -e 'type == "object"' "$settings" >/dev/null 2>&1; then
    say "$settings is not a JSON object; not changed. Register the hooks by hand."
    return
  fi
  tmp="$(mktemp)"
  if [ -e "$settings" ]; then cat "$settings"; else echo '{}'; fi |
    jq --slurpfile ref "$ref" '
      def legacy: test("/\\.claude/hooks/(guard_protected_commit|guard_branch_scoped_git|guard_merge_confirmation)\\.sh");
      (if .hooks then .hooks |= with_entries(.value |= (map(.hooks |= map(select((.command // "") | legacy | not)))
        | map(select((.hooks | length) > 0)))) else . end)
      | reduce ($ref[0].hooks | to_entries[]) as $event (.;
        reduce $event.value[] as $entry (.;
          [.. | objects | .command? | strings] as $have
          | ($entry.hooks | map(select(.command as $c | $have | index($c) | not))) as $missing
          | if ($missing | length) == 0 then .
            else .hooks[$event.key] = ((.hooks[$event.key] // []) + [$entry + {hooks: $missing}])
            end))' >"$tmp"
  if [ -e "$settings" ] && cmp -s "$tmp" <(jq . "$settings"); then
    rm -f "$tmp"
    say "$settings: hooks already registered"
  else
    mv "$tmp" "$settings"
    say "$settings: hooks registered; commit it so every clone gets them."
  fi
}

if [ "$manager" = auto ]; then
  manager="$(detect_manager)"
fi
echo "@lumina-w/dev-standards in $repo_root (manager: $manager)"
case "$manager" in
  none) install_native ;;
  lefthook) install_lefthook ;;
  husky) install_husky ;;
esac
install_claude
