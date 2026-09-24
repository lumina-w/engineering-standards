# @lumina-w/dev-standards

## Propósito

Paquete npm privado que centraliza las convenciones de git de los repositorios de Lúmina W (terracore-back, terracore-front, terracore-page y, más adelante, OKroot, blog.luminaw.co y wavival.dev).

Incluye:

- Configuración de commitlint para Conventional Commits estricto, con los scopes: `api`, `ui`, `db`, `auth`, `ci`, `deploy`, `docs`, `config`, `tests`, `security`, `deps`, `core`, `seo`, `a11y`.
- Hooks de git (`hooks/`): `guard_commit_format.sh`, `guard_protected_commit.sh`, `guard_push_chain.sh`, `guard_merge_confirmation.sh`.
- Adaptadores de Claude Code (`claude-hooks/`) que aplican las mismas reglas a los comandos que corre un agente.
- Plantillas de reenvío (`husky-templates/`) para Husky y para hooks nativos que ya existen.

El paquete no reemplaza el gestor de hooks de cada repositorio (lefthook, hooks nativos o Husky): cada uno reenvía hacia los hooks definidos aquí.

## Arquitectura

Las reglas viven en un solo lugar, la capa 1. La capa 2 no tiene reglas propias: traduce.

**Capa 1: hooks nativos de git (`hooks/`).** Cada script es un hook de git y también se puede correr solo (standalone); `exit 0` permite y `exit 1` bloquea.

- `guard_commit_format.sh` (`commit-msg`): formato `<tipo>(<scope>): <descripción>`, tipos y scopes cerrados, minúscula tras `: `, sin punto final, header de 72 caracteres como máximo, sin raya larga. No valida el formato de los mensajes que genera git (Merge, `Revert "..."`, `fixup!`/`squash!`/`amend!`).
- `guard_protected_commit.sh` (`pre-commit`): ningún commit directo en `dev`, `stg` ni `main`. Concluir un merge con conflictos no es un commit directo: se valida como merge.
- `guard_push_chain.sh` (`pre-push`): `dev` acepta push desde cualquier rama, `stg` solo desde `dev` y `main` solo desde `stg`. Empujar la misma rama (`stg:stg`) se permite si todo commit nuevo ya está en la rama de origen requerida. Borrar `stg` o `main` se bloquea.
- `guard_merge_confirmation.sh` (`pre-merge-commit`): todo merge se bloquea salvo que el entorno tenga `LUMINA_MERGE_CONFIRMED=1`. Antes aplica la cadena `dev -> stg -> main` a lo que se mergea; la confirmación no levanta esa regla.

Confirmar un merge:

```sh
LUMINA_MERGE_CONFIRMED=1 git merge --no-ff feature/x
```

**Capa 2: adaptadores de Claude Code (`claude-hooks/`).** Hooks `PreToolUse` con matcher `Bash`. Leen el JSON de Claude Code, ubican cada `git commit`, `git push`, `git merge` o `gh pr merge` del comando, llaman al script de la capa 1 que corresponde y traducen su resultado:

- `guard_protected_commit.sh`: `git commit` -> `guard_protected_commit.sh`.
- `guard_branch_scoped_git.sh`: `git push` -> `guard_push_chain.sh`, con las refs que el push enviaría.
- `guard_merge_confirmation.sh`: `git merge` y `gh pr merge` -> `guard_merge_confirmation.sh`.

Resultado:

- Script con `exit 1`: `deny`, con el mensaje del script como motivo.
- Script con `exit 0`: sin decisión; rige el flujo normal de permisos de Claude Code. Nunca emiten `allow`.
- `ask` solo cuando el resultado no se puede saber sin ejecutar (variables, `bash -c`, cambio de rama previo en el mismo comando) y cuando el propio comando fija `LUMINA_MERGE_CONFIRMED=1`, porque un agente no puede confirmar su propio merge.
- `gh pr merge` solo pasa por la confirmación; su rama base la valida `validate-pr-base.yml` en CI.

Los adaptadores aplican las reglas aunque el comando use `--no-verify`, que salta la capa 1. Requieren `jq`.

## Instalación

Desde la raíz del repo consumidor, con el paquete instalado:

```sh
bash node_modules/@lumina-w/dev-standards/setup.sh
```

Opciones:

- `--manager=auto|none|lefthook|husky`: fuerza el gestor en vez de detectarlo (`auto` por defecto).
- `--claude`: crea `.claude/` si no existe e instala la capa 2.

Qué hace según el gestor detectado:

- **Sin gestor** (hooks nativos): crea en el directorio de hooks de git (`.git/hooks` o `core.hooksPath`) un symlink por evento hacia `hooks/`. Si el evento ya tiene un hook propio, como el `pre-push` nativo, le inserta el reenvío al inicio y conserva el resto; el hook propio sigue recibiendo el mismo stdin.
- **lefthook** (`lefthook.yml`): genera `lefthook-lumina.yml` con los comandos de reenvío, lo agrega a `extends` del config y corre `lefthook install`. En lefthook la guardia de rama también corre en `commit-msg`, porque lefthook omite los jobs de `pre-commit` cuando no hay archivos preparados.
- **Husky** (`.husky/`): inserta el reenvío al inicio de `.husky/<evento>`, o crea el archivo si no existe.

Capa 2, si existe `.claude/` o se usa `--claude`: crea symlinks de `claude-hooks/` en `.claude/hooks/`. El registro no es automático: agrega a `.claude/settings.json` los hooks de `node_modules/@lumina-w/dev-standards/claude-hooks/settings.json`.

`setup.sh` es idempotente: correrlo de nuevo no duplica nada.

## Uso

Cada repo consumidor hereda la config de commitlint con este `.commitlintrc.json` mínimo:

```json
{
  "extends": ["@lumina-w/dev-standards/commitlint"]
}
```
