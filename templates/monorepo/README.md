# Product monorepo starter

Root files for a Lúmina W product monorepo: one pnpm workspace, one
`pnpm-lock.yaml`, Turborepo, lefthook and a single CI gate. Requires Node 24,
`pnpm@11.10.0`, uv and Docker.

```text
<product>/
├── api/      Django API (Python, uv)
├── web/      Vite React application
├── ui/       React component library @<product>/ui, never published
├── page/     Astro landing, deployed on Vercel
├── docs/     Astro Starlight public documentation, deployed on Vercel
└── deploy/   VPS Compose files and deploy scripts
```

`web` and `page` depend on `ui` as `"@<product>/ui": "workspace:^X.Y.Z"`, so
Turborepo builds `ui` first (`dependsOn: ["^build"]`).

## Contents

<!-- toc -->
- [Use it](#use-it)
- [Scripts](#scripts)
- [Docker build contexts](#docker-build-contexts)
- [CI and release](#ci-and-release)
- [Files](#files)
<!-- tocstop -->

## Use it

1. Copy every file of this folder, dotfiles included, into the repository
   root. Start each component from its own template (`django-backend`,
   `react-application`, `react-design-system`, `astro-landing`,
   `astro-documentation`) inside its folder.
2. Replace the placeholders: `<product>` with the product slug from
   `rules/environments.json`, `<api-port>` in `api/package.json` with the
   product's `api` port from the same file, and `vX.Y.Z` with the current
   engineering-standards release.
3. Name the workspace packages `api`, `web`, `page` and `docs`, and the
   library `@<product>/ui`: the `api#<task>` entries in `turbo.json` and the
   `--filter` of `pnpm run` scripts use those names.
4. Give every component the scripts of the root list that apply to it. A
   script that does not apply prints that it is not applicable and exits 0,
   as `api/package.json` shows.
5. Run `pnpm run setup` and commit `pnpm-lock.yaml` and `api/uv.lock`.

Always type `pnpm run setup`, never `pnpm setup`: `pnpm setup` is a pnpm
built-in that edits the shell profile. The same applies to any script whose
name matches a pnpm command, so the habit is `pnpm run <script>` for all of
them. `pnpm run help` lists every root script with its description.

## Scripts

Every product exposes the same root script names. Component tasks (`build`,
`lint`, `typecheck`, `test*`, `format*`, `storybook:build`, `clean`) delegate
to `turbo run <task>`. Infrastructure scripts call `docker compose` with
`.env.local` and expect the Compose services `db`, `cache` and `mail`, plus
`worker` and `scheduler` for `dev:workers`. Database and API scripts delegate
to `pnpm --filter api run <script>`, which calls `uv run`.

- `pnpm run check` runs `lint`, `format:check`, `typecheck` and
  `test:affected`, the same tasks the CI jobs run on the components a PR
  changes. `test:affected` compares against `TURBO_SCM_BASE`, `origin/dev`
  by default.
- `infra:nuke`, `db:reset` and `db:restore` go through
  `scripts/guard-local.mjs`. It refuses unless `APP_ENV` is `local` (an
  exported value wins over the one in `.env.local`) and a person types `yes`
  at an interactive prompt.
- Descriptions live in `"scripts-help"` in the root `package.json`.
  `pnpm run help` warns about a script without a description and about a
  description without a script.
- `api:manage` passes its arguments through: `pnpm run api:manage --
  createsuperuser`. `api` also has `deps:add`, `deps:remove` and
  `deps:upgrade` over `uv add`, `uv remove` and `uv lock --upgrade-package`
  (`pnpm --filter api run deps:add -- httpx`).
- `release:dry` asks `release.yml` for a run on `stg`; a manual run is always
  a dry run.

## Docker build contexts

`api/Dockerfile` and `web/Dockerfile` build from the repository root
(`docker build --file web/Dockerfile .`), because `web` needs the root
lockfile and the `ui` package. BuildKit reads `<folder>/Dockerfile.dockerignore`
next to each Dockerfile instead of the root `.dockerignore`, so each image gets
its own ignore file: `api/Dockerfile.dockerignore` lets only `api/` in, and
`web/Dockerfile.dockerignore` leaves out `api/`, `page/` and `docs/` but keeps
their `package.json` files, so `pnpm install --frozen-lockfile` sees the same
workspace as the lockfile. The root `.dockerignore` is the fallback for any
other root-context build.

## CI and release

`.github/workflows/ci.yml` runs on every pull request. The `changes` job
detects the components a PR touches; a change to `ui/` also runs `web` and
`page`, and a change to a root file (`package.json`, `pnpm-lock.yaml`,
`pnpm-workspace.yaml`, `turbo.json`, `lefthook.yml`, `.commitlintrc.json`,
`scripts/`, the workflow itself) runs every component. Make `gate` the only
required check: it fails when any needed job failed or was cancelled and
passes when they passed or were skipped.

`.github/workflows/release.yml` calls `shared-release-flow.yml` on every push
to `stg` and `main` with one entry per component in `components` and the
product manifest `docs/versions.json`. It needs the organization secret
`RELEASE_APP_PRIVATE_KEY`.

Every action is pinned by commit SHA. The SHAs of `dorny/paths-filter`
(v4.0.3), `astral-sh/setup-uv` (v10.4.2) and `pnpm/action-setup` (v6.1.0)
were resolved from their release tags; `actions/checkout` and
`actions/setup-node` reuse the SHAs the shared workflows already pin. The jobs
run on `ubuntu-latest`; a private repository sets its own runner labels.

## Files

| File | Purpose |
| --- | --- |
| `package.json` | Root scripts, `scripts-help`, pinned `packageManager`, turbo, lefthook and commitlint |
| `pnpm-workspace.yaml` | Workspace packages and the release-age delay; isolated linker (pnpm default) |
| `turbo.json` | Task graph, inputs and outputs, Python inputs for `api` |
| `lefthook.yml` | Pre-commit formatting per component, commitlint on `commit-msg` |
| `.commitlintrc.json` | Shared Conventional Commits rules from `@lumina-w/dev-standards` |
| `.gitignore` | Build output, caches, local env files, `.backups/` and agent worktrees |
| `.dockerignore` | Fallback ignore file for root-context builds |
| `api/package.json` | Script wrapper over `uv run`, no dependencies |
| `api/Dockerfile.dockerignore` | Ignore file for `api/Dockerfile` |
| `web/Dockerfile.dockerignore` | Ignore file for `web/Dockerfile` |
| `scripts/help.mjs` | Prints the root scripts and their descriptions |
| `scripts/guard-local.mjs` | Confirmation guard for destructive scripts |
| `.github/workflows/ci.yml` | Path-filtered CI with the `gate` required check |
| `.github/workflows/release.yml` | Per-component release on `stg` and `main` |
