# @lumina-w/dev-standards

## Propósito

Paquete npm privado que centraliza las convenciones de git de los repositorios de Lúmina W (terracore-back, terracore-front, terracore-page y, más adelante, OKroot, blog.luminaw.co y wavival.dev).

Incluye:

- Configuración de commitlint para Conventional Commits estricto, con los scopes: `api`, `ui`, `db`, `auth`, `ci`, `deploy`, `docs`, `config`, `tests`, `security`, `deps`, `core`, `seo`, `a11y`.
- Hooks de git globales (`guard_commit_format.sh`, `guard_protected_commit.sh`, `guard_merge_confirmation.sh`).
- Plantillas para repositorios que usan Husky.

El paquete no reemplaza el gestor de hooks de cada repositorio (lefthook, hooks nativos o Husky): cada uno reenvía hacia los hooks globales definidos aquí.

## Uso

Cada repo consumidor hereda la config de commitlint con este `.commitlintrc.json` mínimo:

```json
{
  "extends": ["@lumina-w/dev-standards/commitlint"]
}
```
