#!/usr/bin/env bash
# setup.sh: instala las guardias de @lumina-w/dev-standards en un repo consumidor.
#
# Uso, desde el repo consumidor:
#   bash node_modules/@lumina-w/dev-standards/setup.sh [--manager=auto|none|lefthook|husky] [--claude]
#
# Capa 1, hooks de git (commit-msg, pre-commit, pre-push, pre-merge-commit):
#   none      symlink de cada guardia en el directorio de hooks de git. Si el
#             evento ya tiene un hook propio, se le inserta el reenvío al inicio
#             en vez de reemplazarlo.
#   lefthook  genera lefthook-lumina.yml y lo agrega a `extends` del config.
#   husky     inserta el reenvío al inicio de .husky/<evento> (lo crea si falta).
# Capa 2, Claude Code: si existe .claude/ (o con --claude), symlinks de
#   claude-hooks/ en .claude/hooks/. El registro en .claude/settings.json es
#   manual, con claude-hooks/settings.json como referencia.
# Es idempotente: correrlo de nuevo no duplica nada.

set -euo pipefail
shopt -u patsub_replacement 2>/dev/null || true

EVENTS='commit-msg pre-commit pre-push pre-merge-commit'
CLAUDE_HOOKS='guard_protected_commit.sh guard_branch_scoped_git.sh guard_merge_confirmation.sh'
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
warn() { printf '[setup] Aviso: %s\n' "$*" >&2; }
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
      sed -n '2,17p' "${BASH_SOURCE[0]}"
      exit 0
      ;;
    *) die "Opción desconocida: $arg" ;;
  esac
done
case "$manager" in
  auto | none | lefthook | husky) ;;
  *) die "--manager debe ser auto, none, lefthook o husky." ;;
esac

pkg_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
repo_root="$(git rev-parse --show-toplevel 2>/dev/null)" || die "Corre setup.sh dentro del repo consumidor."
repo_root="$(cd "$repo_root" && pwd -P)"
cd "$repo_root"

# Ruta del paquete tal como la ven los hooks: git, lefthook y Husky los corren
# desde la raíz del repo, así que es relativa cuando el paquete está dentro.
if [ -d node_modules/@lumina-w/dev-standards ] &&
  [ "$(cd node_modules/@lumina-w/dev-standards && pwd -P)" = "$pkg_dir" ]; then
  pkg_ref=node_modules/@lumina-w/dev-standards
elif [ "${pkg_dir#"$repo_root"/}" != "$pkg_dir" ]; then
  pkg_ref="${pkg_dir#"$repo_root"/}"
else
  pkg_ref="$pkg_dir"
  warn "el paquete está fuera del repo; se usa la ruta absoluta $pkg_dir."
fi

# link_target <dir-del-link> <destino>: destino para `ln -s`, relativo cuando
# ambos están dentro del repo.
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
    if [ -n "$part" ] && [ "$part" != . ]; then up="../$up"; fi
  done
  printf '%s%s' "$up" "$target"
}

# Ruta real (un nivel) a la que apunta el symlink $1.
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

# Inserta el reenvío al inicio de un hook existente (tras el shebang y la
# línea de husky.sh de Husky v8), para que corra antes y reciba el stdin.
insert_block() {
  local file="$1" event="$2" first second skip=0 tmp
  if grep -qF "$MARK_BEGIN" "$file"; then
    say "$file: el reenvío ya estaba"
    return
  fi
  first="$(head -n 1 "$file")"
  case "$first" in
    '#!'*sh*) skip=1 ;;
    '#!'*)
      say "$file: no es un script de shell ($first); agrega a mano el contenido de husky-templates/$event."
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
  say "$file: reenvío insertado al inicio"
}

detect_manager() {
  local husky=0 lefthook=0 c
  [ -d .husky ] && husky=1
  for c in lefthook.yml lefthook.yaml .lefthook.yml .lefthook.yaml \
    lefthook.toml lefthook.json .lefthook.toml .lefthook.json; do
    [ -f "$c" ] && lefthook=1
  done
  if [ "$husky" = 1 ] && [ "$lefthook" = 1 ]; then
    die "Hay Husky y lefthook; indica cuál con --manager=husky o --manager=lefthook."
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
  echo "Capa 1, sin gestor: $hooks_dir"
  for event in $EVENTS; do
    script="$(script_for "$event")"
    dest="$hooks_dir/$event"
    target="$(link_target "$hooks_dir" "$pkg_ref/hooks/$script")"
    if is_our_link "$dest" "$target" "$pkg_dir/hooks/$script"; then
      say "$event: ya instalado"
    elif [ -L "$dest" ]; then
      say "$event: es un symlink ajeno ($(readlink "$dest")); no se toca. Agrega a mano husky-templates/$event."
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
  echo "Capa 1, Husky: .husky/"
  case "$(git config --get core.hooksPath || true)" in
    *.husky*) ;;
    *) warn "core.hooksPath no apunta a .husky; Husky no parece activo (npm install o npx husky)." ;;
  esac
  for event in $EVENTS; do
    dest=".husky/$event"
    if [ -f "$dest" ]; then
      insert_block "$dest" "$event"
    else
      render_block "$event" >"$dest"
      chmod +x "$dest"
      say "$dest: creado con el reenvío"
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
  [ -n "$config" ] || die "Solo se soporta config de lefthook en YAML (lefthook.yml)."
  echo "Capa 1, lefthook: $config"

  # lefthook omite los jobs de pre-commit sin archivos preparados; la guardia
  # de rama se repite en commit-msg para cubrir `git commit --allow-empty`.
  cat >"$LEFTHOOK_FRAGMENT" <<EOF
# Generado por @lumina-w/dev-standards (setup.sh); se regenera al correrlo.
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
  say "$LEFTHOOK_FRAGMENT: generado"

  if grep -qE "^[[:space:]]*-[[:space:]]*['\"]?$LEFTHOOK_FRAGMENT['\"]?[[:space:]]*\$" "$config"; then
    say "$config: extends ya incluye $LEFTHOOK_FRAGMENT"
  elif grep -qE '^extends:[[:space:]]*$' "$config"; then
    ind="$(awk '/^extends:[[:space:]]*$/ { if ((getline nxt) > 0 && nxt ~ /^[[:space:]]*-/) { match(nxt, /^[[:space:]]*/); print substr(nxt, 1, RLENGTH) } else print "  "; exit }' "$config")"
    tmp="$(mktemp)"
    awk -v item="$ind- $LEFTHOOK_FRAGMENT" '{ print } /^extends:[[:space:]]*$/ && !done { print item; done = 1 }' "$config" >"$tmp"
    cat "$tmp" >"$config"
    rm -f "$tmp"
    say "$config: $LEFTHOOK_FRAGMENT agregado a extends"
  elif grep -qE '^extends:' "$config"; then
    die "extends de $config está en formato inline; agrega $LEFTHOOK_FRAGMENT a mano."
  else
    printf '\nextends:\n  - %s\n' "$LEFTHOOK_FRAGMENT" >>"$config"
    say "$config: extends creado con $LEFTHOOK_FRAGMENT"
  fi

  if [ -x node_modules/.bin/lefthook ]; then
    lh=node_modules/.bin/lefthook
  elif command -v lefthook >/dev/null 2>&1; then
    lh=lefthook
  fi
  if [ -n "$lh" ] && "$lh" install >/dev/null 2>&1; then
    say "lefthook install: eventos sincronizados"
  else
    say "Corre 'lefthook install' para activar los eventos nuevos."
  fi
}

install_claude() {
  local f dest target
  if [ ! -d .claude ] && [ "$want_claude" != 1 ]; then
    echo "Capa 2, Claude Code: no hay .claude/; se omite (usa --claude para crearla)."
    return
  fi
  mkdir -p .claude/hooks
  echo "Capa 2, Claude Code: .claude/hooks/"
  for f in $CLAUDE_HOOKS; do
    dest=".claude/hooks/$f"
    target="$(link_target .claude/hooks "$pkg_ref/claude-hooks/$f")"
    if is_our_link "$dest" "$target" "$pkg_dir/claude-hooks/$f"; then
      say "$f: ya instalado"
    elif [ -e "$dest" ] || [ -L "$dest" ]; then
      say "$f: ya existe un archivo propio; no se reemplaza."
    else
      ln -s "$target" "$dest"
      say "$f -> $target"
    fi
  done
  say "Registra los hooks en .claude/settings.json (referencia: $pkg_ref/claude-hooks/settings.json)."
}

if [ "$manager" = auto ]; then
  manager="$(detect_manager)"
fi
echo "@lumina-w/dev-standards en $repo_root (gestor: $manager)"
case "$manager" in
  none) install_native ;;
  lefthook) install_lefthook ;;
  husky) install_husky ;;
esac
install_claude
