# Monorepo Commands

- Status: **pilot**, with the [Monorepo Standard](monorepo-standard.md).
- Scope: the commands of every product monorepo, local, in CI and on the
  servers.

Every monorepo offers the same command names, so a developer or an agent who
knows one product knows them all. The root `package.json`, `turbo.json`,
`api/package.json`, `scripts/help.mjs` and `lefthook.yml` of
[`templates/monorepo/`](/templates/monorepo/README.md) implement them; each
product copies them as they are. `pnpm run help` prints the list with a
description of each command.

## Contents

<!-- toc -->
- [Rules](#rules)
- [Local: setup](#local-setup)
- [Local: servers](#local-servers)
- [Local: tests](#local-tests)
- [Local: quality](#local-quality)
- [Local: dependencies](#local-dependencies)
- [Local: database, API and contract](#local-database-api-and-contract)
- [Local: build, Docker and release](#local-build-docker-and-release)
- [CI](#ci)
- [Staging and production](#staging-and-production)
- [Vercel](#vercel)
<!-- tocstop -->

## Rules

- Every command runs from the repository root. One component is chosen with
  `--filter=<component>` (or `pnpm --filter <component> <script>`), and
  arguments for the underlying tool go after `--`.
- Every component implements every task name. A task that does not apply
  prints `not applicable` and exits 0, so `turbo run <task>` never fails on a
  missing script.
- Every component task is declared in `turbo.json` with its `inputs` and
  `outputs`, `api/` included, since Turborepo does not infer Python inputs.
- `api/package.json` is a wrapper without dependencies: its scripts call
  `uv run` or `docker compose`.
- Destructive commands (`db:reset`, `infra:nuke`) ask for confirmation and
  refuse to run unless `APP_ENV` is `local`.
- Always `pnpm run setup`, never `pnpm setup`: the second is pnpm's own
  command and configures the shell.

## Local: setup

| Command | What it does |
|---|---|
| `pnpm run setup` | First start in a clean clone: `corepack enable`, `pnpm install --frozen-lockfile`, `uv sync --project api --frozen`, copies `.env.example` to `.env` when missing, `docker compose pull`, installs the git hooks |
| `pnpm run doctor` | Checks Node against `.nvmrc`, pnpm against `packageManager`, `uv`, Docker, and that the ports of [`rules/environments.json`](/rules/environments.json) are free |
| `pnpm run clean` | Removes build output (`dist/`, `.astro/`, `coverage/`, `.pytest_cache/`) and `.turbo/` |
| `pnpm run help` | Lists every command with its description |

## Local: servers

| Command | What it does |
|---|---|
| `pnpm run infra:up`, `infra:down`, `infra:logs` | PostgreSQL, Redis and Mailpit in Docker |
| `pnpm run infra:nuke` | Stops the infrastructure and deletes its volumes (destructive, local only) |
| `pnpm dev` | Infrastructure, the API with autoreload and the web app with HMR, in parallel |
| `pnpm dev --filter=<component>` | One component; `ui` opens Storybook |
| `pnpm run dev:stack` | The whole stack from production images built locally, for parity with staging |
| `pnpm run dev:workers` | The API's Celery worker and beat, when the product has them |
| `pnpm run stop` | Stops everything above |

## Local: tests

| Command | What it does |
|---|---|
| `pnpm test` | Unit and integration tests of every component |
| `pnpm run test:unit` | Unit tests only. API: `pytest -m "not integration"`; JavaScript: `vitest run --project unit` |
| `pnpm run test:integration` | Integration tests only. API: `pytest -m integration` against the local infrastructure; web: Vitest with MSW over `api/openapi.yaml`; ui: rendering of composed components |
| `pnpm run test:e2e` | Playwright against the local stack (`dev` or `dev:stack`) |
| `pnpm run test:e2e --filter=web -- --ui` | Playwright in interactive mode |
| `pnpm run test:watch --filter=<component>` | Vitest watch in JavaScript, `ptw` in the API |
| `pnpm run test:coverage` | Coverage per component, with the threshold of the [Engineering Standard](engineering-standard.md) |
| `pnpm run test:affected` | Unit and integration tests of what changed against `origin/dev` and its dependents (a change in `ui` runs `web` and `page`) |
| `pnpm --filter api test -- tests/farms/test_api.py::test_create` | One API test |
| `pnpm --filter web test -- src/features/x.test.tsx -t "name"` | One JavaScript test |
| `pnpm run test:e2e -- --grep "login"` | One end-to-end test |
| `E2E_BASE_URL=https://<staging host> pnpm run test:e2e` | End-to-end tests against staging, read-only, with the test account |

## Local: quality

| Command | What it does |
|---|---|
| `pnpm run lint`, `lint:fix` | ESLint in JavaScript, `ruff check` in the API |
| `pnpm run format`, `format:check` | Prettier in JavaScript, `ruff format` in the API |
| `pnpm run typecheck` | `tsc` or `astro check` in JavaScript, `mypy` in the API |
| `pnpm run check` | `lint`, `format:check`, `typecheck` and `test:affected`: what the CI gate runs; run it before every push |
| `pnpm run audit` | `pnpm audit --prod`, `pip-audit` and a local gitleaks scan |

## Local: dependencies

| Action | JavaScript (`web`, `ui`, `page`, `docs`) | Python (`api`) |
|---|---|---|
| Add | `pnpm --filter web add <pkg>` (`-D` for development) | `pnpm --filter api run deps:add -- <pkg>` (`uv add`, `--dev` for development) |
| Remove | `pnpm --filter web remove <pkg>` | `pnpm --filter api run deps:remove -- <pkg>` (`uv remove`) |
| Upgrade one | `pnpm --filter web update <pkg> --latest` | `pnpm --filter api run deps:upgrade -- <pkg>` (`uv lock --upgrade-package`) |
| List outdated | `pnpm outdated -r` | `uv tree --outdated --project api` |
| Why it is installed | `pnpm why <pkg>` | `uv tree --invert --package <pkg>` |
| Root tool | `pnpm add -Dw <pkg>` | Not applicable |
| Internal library | `pnpm --filter web add @<product>/ui@workspace:^` | Not applicable |

Routine upgrades come from Renovate, one group per component.

## Local: database, API and contract

| Command | What it does |
|---|---|
| `pnpm run db:migrate` | `manage.py migrate` |
| `pnpm run db:makemigrations -- <app>` | Generates migrations |
| `pnpm run db:check` | Fails when a model change has no migration (also in CI) |
| `pnpm run db:seed` | Development data and the product's fixed accounts |
| `pnpm run db:reset` | Drops and recreates the local database, then migrates and seeds (destructive, local only) |
| `pnpm run db:shell` | `psql` inside the container |
| `pnpm run db:dump`, `db:restore -- <file>` | Dump and load of the local database |
| `pnpm run api:manage -- <command>` | Any Django management command |
| `pnpm run api:shell` | `manage.py shell` |
| `pnpm run api:openapi` | Regenerates `api/openapi.yaml` |
| `pnpm run api:openapi:check` | Fails when the contract is out of date (also in CI) |
| `pnpm run web:types` | Generates the web app's types from `api/openapi.yaml` |

## Local: build, Docker and release

| Command | What it does |
|---|---|
| `pnpm build`, `pnpm build --filter=<component>` | Production build |
| `pnpm run docker:build -- api` (or `web`) | Local image built like CD builds it, from the root context |
| `pnpm run docker:scan -- api` (or `web`) | Trivy over the local image |
| `pnpm run storybook:build` | Static Storybook of `ui` |
| `pnpm run release:dry -- <component>` | The next version, tag and changelog section of a component, without publishing anything |

lefthook formats the staged files and runs commitlint on `commit-msg`. There
is no manual release command.

## CI

| Step | Command |
|---|---|
| Install | `pnpm install --frozen-lockfile`, `uv sync --project api --frozen` |
| Quality and unit tests | `turbo run lint typecheck test:unit --affected` |
| Integration tests | `turbo run test:integration --affected` with PostgreSQL and Redis services |
| Contract and migrations | `pnpm run api:openapi:check`, `pnpm run db:check` |
| Build and images | `turbo run build --affected`; `docker build` of `api` and `web` only when they changed |
| End to end | `pnpm run test:e2e` against the stack started on the runner |
| Security | gitleaks, CodeQL (Python and JavaScript), `pnpm run audit`, Trivy |
| Gate | The `gate` job, `if: always()`: the only required check |

## Staging and production

CD runs these on the VPS; by hand, only the owner or operations, from
`deploy/`. Every script takes `--env stg` or `--env prod`.

| Command | What it does |
|---|---|
| `deploy/deploy.sh --env <env> [--api <digest>] [--web <digest>]` | Deploys by digest (an omitted component keeps its running digest), migrates before the switch, checks health and rolls back by itself on failure |
| `deploy/rollback.sh --env <env> --component <api or web> --to <tag or digest>` | Returns one component to an earlier version |
| `deploy/status.sh --env <env>` | Version, tag and digest each component runs |
| `deploy/health.sh --env <env>` | `GET /api/v1/health/` and `/version.json` |
| `deploy/smoke.sh --env <env>` | Smoke tests after a deploy (CD always runs them) |
| `deploy/logs.sh --env <env> <service> [--follow]` | Logs of the API, the web app, nginx and the workers |
| `deploy/migrate.sh --env <env> [--plan]` | Migrations; `--plan` only shows them |
| `deploy/manage.sh --env <env> -- <command>` | One audited Django management command |
| `deploy/backup.sh`, `deploy/restore.sh --env <env> <file>` | Backup and restore of PostgreSQL and media |
| `deploy/install-cron.sh` | Installs the backup and maintenance cron of the environment |

## Vercel

A preview for each pull request and a production deploy when a change reaches
`main`. The Ignored Build Step is `npx turbo-ignore`, which knows that a
change in `ui` affects `page`. The owner rolls back with
`vercel rollback <deployment> --scope lumina-w` and reads logs with
`vercel logs <url>`.
