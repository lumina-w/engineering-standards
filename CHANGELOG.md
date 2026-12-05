# Changelog

## 0.11.0 (unreleased)

- Add `automerge-main.yml`, the `automerge-dev.yml` counterpart for main-only repos: it arms merge-commit auto-merge on every ready PR into `main`, refusing in a repo with `dev` or when `main` has no required checks. This repo calls it from `automerge.yml`.
- Add the agent standard (`docs/agent-standard.md`): how any AI coding agent, on the owner's or a collaborator's machine or in CI, works in a Lúmina W repo, with team rules only, plus `AGENTS.md` and `CLAUDE.md` templates in `templates/agents/`. `setup.sh` now registers the layer 2 hooks in the committed `.claude/settings.json` when `jq` is available, keeping the file's other settings.
- Release standard: `lumina-w/agents` and `lumina-w/engineering-standards` release automatically on every merge into `main` (the agents major tag moves with them); pull requests are opened with the organization GitHub App `lumina-w-release` instead of `GITHUB_TOKEN`; hotfixes follow `dev -> stg -> main`; rollbacks redeploy the previous image without a new version; promotions with no versionable change deploy by commit SHA; pages, documentation sites and libraries still cut `rc` pre-releases on `stg`.
- `.github/repo-sync.config.yml` lists the managed repos by their current names (`mikairo-*`, `luminaw-os-back`, `luminaw-os-front`), as lumina-w/agents#54 did before the move.
- `repo-sync.yml` runs a daily read-only drift check: a dry run against the latest release of `rules/flow.json` that compares the plan with each managed repo's live settings and branch protection and keeps the issue `repo-sync: drift detected` open while anything differs. Applying stays manual.
- Versioning and release standards: every product has a documentation repository holding its `versions.json` manifest, updated by the release workflow; the product version rises by its repositories' largest increment; reaching production is `v1.0.0` (no more owner-declared `1.0.0` or new `0.x` versions); 90-day API deprecation for outside consumers; libraries publish `-rc.N` from `stg` and releases from `main`; breaking environment or schema changes carry `!`; the public health endpoint returns only status and version. Registry 1.3.0 reserves a docs port for Lúmina OS.
- Container dependencies standard: `uv` with `uv.lock` for Python and `pnpm` for Node only, Renovate as the only dependency bot, toolchain versions read from `.python-version` and `.nvmrc`, a hardened non-root `runtime` image with a health check, a mandatory `.dockerignore`, Trivy scans in CD and a dev container per repository. Pages and documentation sites stay on Vercel, deployed prebuilt.
- Environment registry 1.1.0: `db` and `cache` roles with a reserved port for every product (`db.<product>.localhost`, `cache.<product>.localhost`), checked for repetition with every other port. The environment standard defines `dev` as an environment rather than a test stage (testing happens in `stg`), one container per process, health checks in Compose, servers listening on every interface inside the container, and the `check-environment` CI job.
- Environment registry 1.2.0: a `mail` port (Mailpit) for every product. The environment standard adds product networks (`<product>-net`), fixed Compose project names, `APP_ENV`, sandboxed external services, seed data, backups with monthly restore tests, JSON logs, stg and prod parity, the `America/Bogota` time zone and resource limits.
- Host the shared workflows moved from `lumina-w/agents`: the `shared-*.yml` CI/CD workflows (except the Claude code review), `automerge-dev.yml`, `delete-merged-branches.yml`, `repo-sync.yml` with its config, and the `start-postgres` action. `repo-sync.yml` now reads `rules/flow.json` from its own checkout at the dispatched ref instead of a `dev_standards_ref` input. Reference in `docs/shared-workflows.md`; caller migration plan in `ROADMAP.md`.
- Runner standard: per-product build listeners (`gha-listener-<product>.service`), their configuration layout and the adoption state after the first private repos.
- `register-deploy-runner.sh` also treats a `.runner_migrated` file as an existing registration, as left by newer runner versions.
- Update the runner adoption state after the deploy runners moved to organization groups.
- Add the environment standard (`docs/engineering-standard/environment-standard.md`) and its registry `rules/environments.json`, the single source of truth for environments (`local`, `dev`, `stg`, `prod`), service roles, local hostnames `{role}.{product}.localhost`, local ports, database port blocks and hosted domains of every product. One committed `.env.example` per repository and `.env.<environment>` files that are never committed. A regression test checks the registry for port collisions and ranges.
- Add the versioning standard (`docs/engineering-standard/versioning-standard.md`): semantic versions per repository, product manifests, images by version and digest, API major versions in the URL with a committed OpenAPI contract, libraries published by semantic-release, and versioned schema, env contract, toolchain, base images and infrastructure.
- Amend the container dependencies standard: Docker is mandatory in every environment including `local` and `dev`, every repository has the `deps`, `dev`, `build` and `runtime` stages, and Vercel sites deploy prebuilt from the `build` stage.
- Extend the release standard scope to every product repository in the environment registry.
- Make releases automatic in the release standard: the version is computed from the PR titles that reach each branch, a promotion to `stg` publishes `vX.Y.Z-rc.N`, a promotion to `main` publishes `vX.Y.Z` on the same image digest, and the workflow writes the notes and opens the changelog PR. Only `1.0.0` stays an owner decision.
- Add the image runner to the runner standard: ephemeral `[self-hosted, image, <product>]` runners with their own Docker engine under sysbox, for the Docker jobs of private repos, and `runners/image-runner/` to install them on the build host.
- Add `docs/claude-instructions.md`, the canonical copy of the owner's global Claude Code instructions, read by the `lumina-w/agents` dev and QA agents before every run.
- `docs/claude-instructions.md` holds a byte-for-byte copy of the owner's `~/.claude/CLAUDE.md` below a marker line, so `wavival-coding-config` can check the two copies mechanically instead of by hand.
- Add the container dependencies standard (`docs/engineering-standard/container-dependencies-standard.md`): dependencies are installed once at image build from a lockfile, never at container start or per test run, and CI tests inside the built image with a layer cache.
- Add `runners/register-deploy-runner.sh`, which registers or migrates a product deploy runner on the VPS at the organization level.
- Add the runner standard (`docs/runner-standard.md`): organization-level runner groups per product, build and deploy runner rules, and the current adoption state.

## 0.10.0 (2026-12-04)

- Add the approved engineering policy baseline alongside the existing rules.
- Add opt-in TypeScript, ESLint, Prettier and Renovate configuration baselines.
- Add repository regression checks, a reusable npm CI workflow, and a gated GitHub release workflow.
- Add Astro landing, Astro documentation, React and Next.js starters, and the complete Phase 4 React design system template (`pnpm`, Storybook, Vitest coverage + SSR, Playwright + axe, Semantic Release and GitHub Packages configuration) with its normative specification.
- Add Django backend and Python internal tool starters and a provider-neutral infrastructure structure.
- Include corporate documentation and existing contracts in the package.
- Preserve existing package entry points and hooks.
- Internal commercial contract 1.1.0 (standard 1.3.0): optional `GET /profile` resource (capability `profile`) for each product's commercial profile.
- Internal product integration standard 1.3.1: the commercial model and ADR-014 moved to Lúmina OS's internal documentation; commercial and business documentation never lives in this public repository.
- Add the API reference standard: every backend serves a staff-only OpenAPI reference on its app domain in every environment. The Django backend template serves it with `drf-spectacular` (`/api/v1/schema/`, `/api/v1/docs/`, `/api/v1/redoc/`, self-hosted assets, `/internal/` routes excluded) and tests it.

Earlier versions are documented in the repository history and tags.
