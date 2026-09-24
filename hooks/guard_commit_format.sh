#!/usr/bin/env bash
# guard_commit_format.sh: hook commit-msg de git.
# Valida el mensaje de commit contra la convención de Lúmina W.
# Capa redundante a commitlint para cuando este no corra.
#
# Uso: guard_commit_format.sh <ruta-del-archivo-del-mensaje>

set -u

TYPES='feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert'
SCOPES='api|ui|db|auth|ci|deploy|docs|config|tests|security|deps|core|seo|a11y'
MAX_HEADER=72
EM_DASH="$(printf '\342\200\224')"

msg_file="${1:-}"
if [ -z "$msg_file" ] || [ ! -f "$msg_file" ]; then
  echo "[guard_commit_format] No se recibió el archivo del mensaje de commit." >&2
  exit 1
fi

comment_char="$(git config --get core.commentChar 2>/dev/null || true)"
case "$comment_char" in '' | auto) comment_char='#' ;; esac

# Mensaje efectivo: sin líneas de comentario y sin el diff que agrega `git commit -v`.
message="$(awk -v c="$comment_char" '
  $0 == c " ------------------------ >8 ------------------------" { exit }
  index($0, c) == 1 { next }
  { print }
' "$msg_file")"

header="$(printf '%s\n' "$message" | awk 'NF { print; exit }' | sed -e 's/[[:space:]]*$//')"

errors=''
add_error() {
  errors="${errors}  - $1
"
}

if printf '%s\n' "$message" | LC_ALL=C grep -q "$EM_DASH"; then
  add_error "contiene raya larga (${EM_DASH}); usa guion (-) o reescribe la frase"
fi

# Mensajes que genera git (merge, revert, fixup!/squash!/amend!) no se validan
# en formato, igual que commitlint.
case "$header" in
  'Merge '* | 'Revert "'* | 'fixup! '* | 'squash! '* | 'amend! '*) skip_format=1 ;;
  *) skip_format=0 ;;
esac

if [ -z "$header" ]; then
  add_error "el mensaje está vacío"
elif [ "$skip_format" -eq 0 ]; then
  shape='^([^():!]*)(\(([^()]*)\))?(!)?:(.*)$'
  if [[ ! "$header" =~ $shape ]]; then
    add_error "formato inválido; se espera <tipo>(<scope>): <descripción>"
  else
    type="${BASH_REMATCH[1]}"
    has_scope="${BASH_REMATCH[2]}"
    scope="${BASH_REMATCH[3]}"
    rest="${BASH_REMATCH[5]}"

    if [[ ! "$type" =~ ^($TYPES)$ ]]; then
      add_error "tipo '${type}' no permitido"
    fi

    if [ -z "$has_scope" ] || [ -z "$scope" ]; then
      add_error "el scope es obligatorio y no puede estar vacío"
    elif [[ ! "$scope" =~ ^($SCOPES)$ ]]; then
      add_error "scope '${scope}' no permitido"
    fi

    if [ -z "$rest" ]; then
      add_error "falta la descripción después de ':'"
    elif [ "${rest:0:1}" != ' ' ]; then
      add_error "falta un espacio después de ':'"
    else
      desc="${rest# }"
      case "$desc" in
        [abcdefghijklmnopqrstuvwxyz]* | á* | é* | í* | ó* | ú* | ü* | ñ*) ;;
        *) add_error "la descripción debe empezar con minúscula justo después de ': '" ;;
      esac
      case "$desc" in
        *.) add_error "la descripción no debe terminar en punto" ;;
      esac
    fi
  fi

  header_len="$(printf '%s' "$header" | LC_ALL=C tr -d '\200-\277' | wc -c | tr -d ' ')"
  if [ "$header_len" -gt "$MAX_HEADER" ]; then
    add_error "el header tiene ${header_len} caracteres; el máximo es ${MAX_HEADER}"
  fi
fi

if [ -n "$errors" ]; then
  {
    echo "[guard_commit_format] Commit rechazado. El mensaje no cumple la convención:"
    printf '%s' "$errors"
    echo
    echo "  Header recibido: ${header}"
    echo "  Formato: <tipo>(<scope>): <descripción>"
    echo "  Tipos:   ${TYPES//|/, }"
    echo "  Scopes:  ${SCOPES//|/, }"
  } >&2
  exit 1
fi

exit 0
