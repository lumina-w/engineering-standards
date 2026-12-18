# Container Dependencies Standard

- Status: Approved by the owner on 2026-12-04; amended on 2026-12-05 (Docker
  in every environment, four stages in every repository, Vercel sites deployed
  prebuilt, `uv` and `pnpm` only, Renovate, hardened runtime, image scanning,
  mandatory `.dockerignore`, dev containers, toolchain versions read from
  their files); amended on 2026-12-14 (baseline majors of the shared
  services and the major upgrade procedure, section 8)
  - Amended on 2026-12-17: workstation Docker Engine with Compose v2 and
    Buildx, local build cache (section 5)
- Scope: every Lúmina W product repository: backends, frontends, landings,
  documentation sites, internal tools, and the shared workflows in
  `lumina-w/engineering-standards` (in `lumina-w/agents` until 2026-12-05)

## Contents

<!-- toc -->
- [Principle](#principle)
- [Rules](#rules)
  - [1. One Dockerfile, layered by how often things change](#1-one-dockerfile-layered-by-how-often-things-change)
  - [2. Locked, reproducible installs](#2-locked-reproducible-installs)
  - [3. A hardened runtime image](#3-a-hardened-runtime-image)
  - [4. Nothing installs at start](#4-nothing-installs-at-start)
  - [5. Local development](#5-local-development)
  - [6. CI](#6-ci)
  - [7. Sites deployed on Vercel and libraries](#7-sites-deployed-on-vercel-and-libraries)
  - [8. Service images and major upgrades](#8-service-images-and-major-upgrades)
- [Verification](#verification)
- [Adoption](#adoption)
<!-- tocstop -->

## Principle

Dependencies are installed once, when the image is built, from a lockfile.
Starting a container, running a test or opening a shell never installs a
dependency. The only way to change the dependencies inside an environment is
to change the lockfile and build a new image.

This applies to local development, CI and every deployed environment
(`dev`, `stg`, `prod`).

## Rules

### 1. One Dockerfile, layered by how often things change

Every repository has one multi-stage Dockerfile with these four stages,
whatever it builds (backend, frontend, page, documentation site or UI
library):

| Stage | Contents | Used by |
|---|---|---|
| `deps` | Base image, system packages, production dependencies from the lockfile | Every other stage |
| `dev` | `deps` plus development and test tooling (test runner, linters, formatters, type checker, Playwright browsers when used) and the source | `local`, `dev` and CI |
| `build` | `deps` plus source, compiled output: static files, bundles, a static site or a library package | `runtime`, the prebuilt Vercel deploy, the package publication |
| `runtime` | Only what production runs: `deps` or the compiled output, no test tooling | `stg` and `prod`; for Vercel sites, the local and dev production preview |

Inside each stage, copy only the manifest and lockfile, install, and only then
copy the source:

```dockerfile
COPY requirements/ requirements/          # or package.json + pnpm-lock.yaml
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-deps --require-hashes -r requirements/base.txt
COPY . .
```

A source change must reuse the dependency layer. A lockfile change must
rebuild it.

### 2. Locked, reproducible installs

- Node: `pnpm` only, installed with `pnpm install --frozen-lockfile` from
  the committed `pnpm-lock.yaml`. The exact `pnpm` version is in the
  `packageManager` field and enabled with Corepack. `npm`, `yarn` and their
  lockfiles are not used.
- Python: `uv` only. Dependencies are declared in `pyproject.toml` and locked
  in the committed `uv.lock` (every direct and transitive version pinned, with
  hashes); the image installs them with `uv sync --frozen`, production
  dependencies in `deps` and the `dev` group in `dev`. Ranges and wildcards
  are allowed in `pyproject.toml` only; what an image installs is always the
  lockfile. `requirements*.txt` files and `pip install` in a Dockerfile are
  not used.
- Every tool CI runs (ruff, black, mypy, eslint, prettier, playwright) is
  pinned in a manifest or lockfile. No ad-hoc `pip install ruff` or
  `npx some-tool@latest` in a workflow.
- Base images are pinned by digest (`python:3.12-slim@sha256:...`). A
  Dockerfile never runs a blanket `apt-get upgrade` or `apk upgrade`.
- Renovate is the only dependency bot, with the shared baseline in
  `configs/renovate`. It updates lockfiles, base image digests, Compose
  service images and GitHub Actions. Patch and minor updates at least 3 days
  old merge themselves once the required checks pass; major updates wait for
  review. Dependabot version updates are off.
- The language versions live once, in `.python-version` and `.nvmrc`. The
  Dockerfile receives them as build arguments (`ARG PYTHON_VERSION`) passed
  by Compose and CI from those files, never as a second hard-coded copy.

### 3. A hardened runtime image

- The `runtime` stage starts from a `slim` (or distroless) image and holds
  only what production runs: no compilers, build tools, package managers'
  caches, test tooling or source maps that are not served.
- It runs as a dedicated non-root user with a fixed UID (`USER app`), and the
  application files are owned by root and read-only for that user.
- It declares a `HEALTHCHECK` that calls the service's own health endpoint
  (`/api/v1/health` for a backend).
- Every repository has a `.dockerignore` that excludes at least `.env*`
  (except `.env.example`), `.git`, `node_modules`, `.venv`, build output,
  caches, coverage reports and local credentials files, so a local build can
  never copy a secret into an image.

### 4. Nothing installs at start

Entrypoints, compose `command:` values and process managers run migrations,
health checks and the server. They never run `pip install`, `npm install`,
`pnpm install`, `npx` with a download, or `playwright install`. Static assets
(`collectstatic`, `vite build`) are produced at build time too.

### 5. Local development

- `docker compose` builds the `dev` target. The source is bind-mounted for
  live reload. The dependencies stay where the image put them, outside the
  mounted source tree: `/opt/venv` for Python, and for Node an anonymous
  volume over `node_modules` that is renewed on every rebuild.
- Named volumes over `node_modules` or a virtualenv are not allowed: they keep
  the first install forever and hide lockfile changes.
- A dependency change is picked up by rebuilding: `docker compose up --build
  --renew-anon-volumes`, or `docker compose watch` with a `rebuild` action on
  the manifest and lockfile.
- Each repository has a `.devcontainer/devcontainer.json` that attaches the
  editor to the `dev` service of its Compose file, so the editor's language
  server, linters and debugger use the dependencies inside the image. Nothing
  is installed on the workstation for the editor either. In a repository with
  no root `package.json`, its `postCreateCommand` also installs the
  engineering-standards git and Claude Code hooks
  (`templates/devcontainer/install-standards.sh`).
- Running tests locally means running them in the `dev` image
  (`docker compose run --rm api pytest`), the same image CI uses.
- Every work branch, created from `dev` with the branch naming convention, is
  developed in this environment: the developer or agent starts it right after
  creating the branch and installs, tests and runs everything inside it.
  Missing Docker support in a repository is fixed in that repository, never
  worked around by installing on the workstation. The agent rules are in the
  [Agent standard](/docs/agent-standard.md#develop-inside-the-container).
- Docker is mandatory in every environment, `local` and `dev` included, so
  that a repository behaves as it does in production. The workstation has
  Docker Engine with the Compose v2 and Buildx plugins, and git, and nothing
  else is installed on it. Without Buildx, Compose falls back to the classic
  builder and reuses the layer cache poorly. Hostnames, ports and env files
  follow the [Environment Standard](environment-standard.md).
- The `dev` images (`<product>-<component>:dev`) and the BuildKit cache
  persist on the workstation between sessions: an unchanged lockfile reuses
  them, so a new session or worktree installs nothing again. Cleanup is
  `docker builder prune` or removing one product's images, never a routine
  `docker system prune -a`, which throws away every product's images and
  cache.

### 6. CI

- A pipeline builds the `dev` image once per run, with BuildKit and a layer
  cache (`docker/setup-buildx-action` plus `cache-from` and `cache-to`,
  `type=gha` or a registry cache). An unchanged lockfile reuses the
  dependency layer, so a run installs nothing.
- Lint, type checks and tests run inside that image. Jobs that need it share
  it as an artifact or as a `sha`-tagged image in GHCR. They do not each
  install dependencies again.
- Service containers (PostgreSQL, Redis) run as job services or with compose,
  pinned to the versions production uses.
- The `runtime` image is built from the same Dockerfile and the same layer
  cache, and a PR proves it builds.
- CD scans the `runtime` image with Trivy before publishing it and fails on
  any critical or high vulnerability that has a fixed version. An accepted
  exception is listed in `.trivyignore` with the reason and an expiry date.
- CD publishes the `runtime` image and deploys it by digest. It does not
  install dependencies on the runner, and it does not rerun the PR's test
  suite on the host.
- Jobs that need a Docker daemon run on runners that have one (see the
  [runner standard](/docs/runner-standard.md)).

### 7. Sites deployed on Vercel and libraries

Pages and documentation sites deployed on Vercel, and UI libraries, follow
rules 1 to 6 like every other repository:

- `local` and `dev` run them from the `dev` stage in Compose.
- A site is built in the `build` stage and deployed with
  `vercel deploy --prebuilt` from that output, so Vercel installs and builds
  nothing; the `runtime` stage (a static file server) previews it locally as
  production serves it.
- A library is built and published from the `build` stage; its Storybook runs
  from the `dev` stage.

### 8. Service images and major upgrades

Every repository runs the same major version of each shared service and
workflow, in every place it appears: the local Compose file, the CI job
services, the deploy Compose file and the workflow callers. The baseline:

| Tool | Major | Where it is pinned |
|---|---|---|
| PostgreSQL | `19` (`postgres:19-alpine` in Compose, `postgres:19` in CI) | Compose files, CI services |
| Redis | `8` (`redis:8-alpine` in Compose, `redis:8` in CI) | Compose files, CI services |
| certbot | `v5` (`certbot/certbot:v5.x.y`) | Deploy Compose file |
| `lumina-w/agents` workflows | `v6` | `claude.yml`, `qa.yml`, `claude-code-review.yml` |

A major upgrade is one pull request per tool against `dev`, changing every
place at once, so local, CI and the deployed environments never run
different majors. Renovate opens these PRs and they wait for review:

- Clean, green checks and no migration needed: reviewed and merged as it is.
- Conflicting, missing a file, or needing a migration: closed with a comment
  that links this section, and replaced by an own PR that follows the
  procedure below. Closing it stops Renovate from proposing that major
  again, so the own PR is opened at the same time.

Procedure per tool:

- **PostgreSQL.** A major version cannot read the data directory of an
  older one.
  - No environment holds data yet: change the image tags and run the full
    test suite and the backup and restore tests.
  - An environment holds data: take a `pg_dump` backup with the deploy
    backup script, change the image, start the new server on a fresh
    volume, restore the backup, run the migrations and check the
    application. Rehearse it in `stg` with a copy of the `prod` backup
    before `prod`. Keep the old volume until the new one is verified.
- **Redis.** Redis holds cache, the broker queue and task results, never
  data that must survive. Change the image tags and run the full test
  suite. Before a deploy, let the workers drain the queue.
- **certbot.** Change the image tag and check that every `certbot`
  subcommand and flag the deploy scripts use still exists in the new major
  (its changelog lists removals). Run the certificate renewal in `stg` with
  `--dry-run` before `prod`.
- **`lumina-w/agents` workflows.** Read the release notes of the new major
  and apply every breaking change to the callers and to the repository
  settings (secrets, variables, GitHub Apps) in the same PR.

A repository that adopts a new baseline major updates its own docs in the
same PR. The baseline itself changes here first, in its own PR, and the
product repositories follow it.

## Verification

A repository complies when:

- `docker build --target runtime .` and `docker build --target dev .`
  succeed from a clean cache, and a source-only change rebuilds without
  re-running the install step.
- No entrypoint, compose file or workflow step runs an install outside a
  Dockerfile.
- CI test jobs run in the built `dev` image.
- the repository has `uv.lock` or `pnpm-lock.yaml` and no other lockfile or
  `requirements*.txt`;
- `docker run --rm <runtime image> id -u` is not `0`, and the image has a
  `HEALTHCHECK`;
- `.dockerignore` excludes `.env*`, and the Trivy scan in CD passes;
- `.devcontainer/devcontainer.json` opens the editor in the `dev` service.

## Adoption

Adoption is tracked per repository in a PR against each repository's `dev`
branch, starting with the shared workflows (now in this repo, see
[Shared workflows](/docs/shared-workflows.md)). Their
callers inherit the change: `shared-ci-django`, `shared-ci-vite-react`,
`shared-ci-astro` and `shared-cd-docker-publish`. The audit of 2026-12-04
found that no container reinstalls at start. The gaps are:

- CI installs on the host: the shared CI workflows run the checks inside the
  `dev` image only when the caller sets `test-image-target`;
- CI builds have no layer cache;
- Python requirements are not fully locked;
- base image tags float;
- Python repositories use `requirements*.txt` and `pip`, not `uv`;
- Dependabot is used instead of Renovate;
- runtime images run as root or have no health check, and only
  `luminaw-os-back` scans images (`shared-cd-docker-publish.yml` scans every
  image it publishes since 0.15.0, once a repository calls it);
- `.dockerignore` files miss env files (`luminaw-os-back` copies
  `.env.integration.json` into a local build);
- no repository has a dev container;
- the local `node_modules` named volume in `mikairo-front`;
- pages, documentation sites and UI libraries have no Dockerfile, and
  `local` and `dev` run without Docker in most repositories.
