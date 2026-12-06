# Adoption checklist

What to test in each repository to call it adopted. Every item is a flow to
run end to end on GitHub (or a command to run locally), not a file to look
at: a workflow file that exists but never ran proves nothing.

Status on 2026-12-06, read from each repository's `dev` after the container
adoption PRs (luminaw-os-back#99, luminaw-os-front#65), with the shared
workflows at v0.30.0. Mark an item `[x]` only after watching it
pass, and write where (run URL, PR number, command output).

Order: public repositories first (CI on `ubuntu-latest`), private
repositories later (CI on the self-hosted build and image runners, see
[Runner standard](runner-standard.md)). This first pass covers
`luminaw-os-back` and `luminaw-os-front`, both public.

## 1. Definition of adopted (every flow repo)

### 1.1 Agent and git flow text

- [ ] `.agents/agent-standard.md` is byte-identical to
  [`docs/agent-standard.md`](agent-standard.md) of the pinned release
  (`cmp` against the tag).
- [ ] `.claude/shared-git-flow.md` is byte-identical to
  [`docs/claude-git-flow.md`](claude-git-flow.md) and its header names the
  current version.
- [ ] `AGENTS.md` points to `.agents/agent-standard.md`.
- [ ] `CLAUDE.md` imports `@AGENTS.md` and `@.claude/shared-git-flow.md`, as
  the agent standard's "How a repository carries it" table says (docs repos
  too; main-only repos import only `@AGENTS.md` and carry no git flow copy).
- [ ] Formatters skip `.agents/` (`.prettierignore` or equivalent).

### 1.2 Enforcement layers

- [ ] Layer 1: `setup.sh` installs the git hooks (from `npm` in a repo with a
  root `package.json`, from the dev container's
  `.devcontainer/install-standards.sh` otherwise); a commit with a bad message
  is rejected locally, and a commit on `dev` is rejected locally.
- [ ] Layer 2: `.claude/settings.json` registers the Claude Code hooks; a
  Claude session cannot commit on `dev` or merge into `stg`/`main`.
- [ ] Layer 3: branch protection on `dev`, `stg` and `main` matches
  [`rules/flow.json`](/rules/flow.json) (`repo-sync.yml` daily check reports
  no drift for the repo).

### 1.2b Path standard

- [ ] `shared-no-parent-paths.yml` runs on every PR and passes: no
  parent-relative path, no relative import (JavaScript family, stylesheets,
  Python).
- [ ] JavaScript and TypeScript projects map `@/` to `src/` (tsconfig and
  Vite or Vitest) and lint relative imports with `no-restricted-imports`;
  Python projects with ruff ban relative imports (`TID252`).

### 1.3 Pull request flow into `dev`

Open one throwaway PR per case and watch the checks.

- [ ] Bad PR title fails `pr-title`; fixing the title passes it.
- [ ] Bad commit message fails `commit-lint`; a Renovate or Dependabot commit
  uses the relaxed config.
- [ ] A PR from a feature branch into `stg` or `main` fails
  `validate-pr-base`; into `dev` passes.
- [ ] Product CI (`ci.yml` gate) passes on a clean PR and fails on a broken
  test.
- [ ] `gitleaks` fails on a committed fake secret.
- [ ] `codeql` and the dependency audit (`security.yml`) run on the PR and on
  their weekly schedule.
- [ ] `automerge-dev` arms auto-merge as `lumina-w-automerge[bot]` (no
  `PROMOTE_TOKEN` fallback warning in the run) on a ready PR, skips a draft, a
  fork, a dependency bot and `lumina-w-release[bot]`; the PR merges with a
  merge commit once checks are green.
- [ ] With `.github/CODEOWNERS` from `templates/codeowners/CODEOWNERS`, a PR
  that changes `.github/workflows/` stays blocked with the owner requested as
  reviewer until the owner approves, even with every check green; the
  engineering-standards upgrade PR merges without that review.
- [ ] `update-behind-prs` updates an open PR left behind by a merge into the
  base, and the PR's checks and auto-merge carry on without a person.
- [ ] `delete-merged-branches` removes the merged head branch.
- [ ] Claude Code Review comments on a human PR and skips (does not fail) a
  PR opened by `lumina-w-release[bot]`.

### 1.4 Promotion and release

- [ ] `promote-dev-to-stg` opens or updates the `dev -> stg` PR on its
  schedule and on `workflow_dispatch`, as `lumina-w-automerge[bot]`, and
  merges it only when every check is green.
- [ ] A merge into `stg` or `main` by anyone other than the owner is refused
  (push allowlist), including the Claude GitHub App and `gh pr merge` from an
  agent session.
- [ ] Automatic release ([Release standard](release-standard.md)): `vX.Y.Z-rc.N`
  on `stg`, `vX.Y.Z` on `main`, changelog written, `versions.json` PR opened in
  the docs repo. Planned workflow, not testable yet.

### 1.5 Delivery (repos with a runtime image)

- [ ] CD on push to `stg` builds the `runtime` image, Trivy passes, the image
  is pushed to GHCR by digest.
- [ ] The deploy job runs on `<product>-vps` only for `stg` and `main`, never
  for a PR (runner group allowlist).
- [ ] With `DEPLOY_ENABLED_STG=true` the stg deploy succeeds and the health
  endpoint answers; with it unset the job skips with a notice.
- [ ] Same for `main` and `DEPLOY_ENABLED_PROD`, run by the owner.

### 1.6 Container dependencies

From [Container dependencies standard](engineering-standard/container-dependencies-standard.md),
"Verification":

- [ ] `docker build --target runtime .` and `--target dev .` succeed from a
  clean cache; a source-only change does not rerun the install step.
- [ ] One lockfile (`uv.lock` or `pnpm-lock.yaml`), no `requirements*.txt`.
- [ ] `docker run --rm <runtime> id -u` is not `0`; the image has a
  `HEALTHCHECK`.
- [ ] `.dockerignore` excludes `.env*`.
- [ ] CI tests run inside the `dev` image.
- [ ] `.devcontainer/devcontainer.json` opens the `dev` service.
- [ ] Renovate (not Dependabot) opens update PRs, and a patch update merges by
  itself after 3 days.

### 1.7 AI agents

- [ ] Labeling an issue `dev-ft-ready` starts the dev agent, which opens a PR
  into `dev` from a correctly named branch.
- [ ] Labeling `testing-qa-ready` starts the QA agent.
- [ ] An `### Adoption` release opens the `Adopt engineering-standards vX.Y.Z`
  issue and the dev agent picks it up. Fails today: the issues pile up
  unprocessed (luminaw-os-back has v0.18.0, v0.27.0, v0.28.0, v0.29.0 and
  v0.30.0 open; ROADMAP "The dev agent ignores the adoption issues").

### 1.8 Release propagation

- [ ] A new engineering-standards release opens `ci(ci): use
  engineering-standards vX.Y.Z` in the repo and it merges by itself (no
  BREAKING section): `merge-release-upgrades.yml` merges it as
  `lumina-w-release` even where `CODEOWNERS` requires the owner's review.
- [ ] An older open upgrade PR is closed as superseded and its branch
  deleted.

### 1.9 Environment and API reference

- [ ] Hostnames, ports and env files follow
  [Environment standard](engineering-standard/environment-standard.md)
  (`check-environment` is planned; check by hand until then).
- [ ] Backends: committed `openapi.yaml` regenerates without diff and
  `oasdiff` runs against `dev` ([API reference](engineering-standard/api-reference-standard.md)).
  Planned check, not testable in CI yet.

### 1.10 Runners (public repos)

- [ ] Every CI and PR job uses `ubuntu-latest`; none points at a build or
  image runner (it would queue forever).
- [ ] Fork pull request workflows require approval for all external
  contributors.

## 2. `luminaw-os-back` (public, Django)

Known state before testing. Items marked "gap" fail today and need an
adoption PR before the test can pass.

| Area | State on `dev` |
|---|---|
| Agent text | copy present but older than the current `docs/agent-standard.md` (gap: recopy); `CLAUDE.md` imports `@AGENTS.md` |
| Git flow copy | equal to v0.23.0, older than the current `docs/claude-git-flow.md` (gap: recopy) |
| Layer 1 and 2 | `.claude/settings.json` present; layer 1 hooks to verify |
| Shared workflows | pinned at v0.30.0; product CI and CD are local (`product-ci.yml`, `cd.yml`), not `shared-ci-django` or `shared-cd-docker-publish` |
| Automerge App, code owners | callers do not pass `AUTOMERGE_APP_PRIVATE_KEY` yet; no `.github/CODEOWNERS` (gap, adoption issues v0.29.0 and v0.30.0) |
| CI in `dev` image | yes (`product-ci.yml` builds `target: dev`) |
| Lockfile | `uv.lock` (and `pnpm-lock.yaml` for assets); no `requirements*.txt` |
| Runtime image | non-root, `HEALTHCHECK` on `/api/v1/health/`, `.trivyignore` with expiring entries |
| Dev container, Renovate | present |
| CD | GHCR plus Trivy, deploy on `lumina-os-vps`, gated by `DEPLOY_ENABLED_*` |
| Release | no `release.yml` (planned standard) |
| API reference | `contract/*/openapi.yaml` committed; no `oasdiff` check (planned) |
| AI agents | `claude.yml`, `qa.yml`, `docs-sync.yml` on `agents@v5` |

Flows to run, in order:

- [ ] 1.3 PR flow, every item.
- [ ] 1.8 propagation: the v0.30.x upgrade PR merged by itself.
- [ ] 1.4 promotion to `stg` and owner-only merge.
- [ ] 1.5 CD to stg (and prod by the owner).
- [ ] 1.7 dev agent and QA agent.
- [ ] 1.10 runners.
- [ ] 1.1, 1.2, 1.6, 1.9 after the adoption PR closes the gaps above.

## 3. `luminaw-os-front` (public, Vite and React)

| Area | State on `dev` |
|---|---|
| Agent text | copy present but older than the current `docs/agent-standard.md` (gap: recopy); `CLAUDE.md` imports `@AGENTS.md`; `.prettierignore` skips `.agents/` |
| Git flow copy | equal to v0.23.0 (gap: recopy) |
| Layer 1 and 2 | `.claude/settings.json` present; layer 1 hooks to verify |
| Shared workflows | pinned at v0.30.0; product CI is local (`product-ci.yml`), run inside the `dev` image |
| Automerge App, code owners | same gap as luminaw-os-back |
| Container | Dockerfile (`deps`, `dev`, `build`, nginx-unprivileged `runtime` with `HEALTHCHECK` on `/healthz`), compose, dev container |
| Lockfile | `pnpm-lock.yaml` |
| Renovate | present |
| CD | `cd.yml` builds the runtime image with Trivy `CRITICAL,HIGH`; where it is served from is still to confirm |
| Release | no `release.yml` (planned standard) |
| AI agents | `claude.yml`, `qa.yml` on `agents@v5` |

Flows to run, in order:

- [ ] 1.3 PR flow, every item.
- [ ] 1.8 propagation: the v0.30.x upgrade PR merged by itself.
- [ ] 1.4 promotion to `stg` and owner-only merge.
- [ ] 1.7 dev agent and QA agent.
- [ ] 1.10 runners.
- [ ] 1.5 once the delivery path is confirmed.
- [ ] 1.1, 1.2, 1.6 after the adoption PR closes the gaps above.

## 4. Pending repositories

Private repositories, after the public pass: their CI moves to
`[self-hosted, build, <product>]` and `[self-hosted, image, <product>]`, or
the shared `web` pool for page, docs and UI repos, so section 1.10 changes and
the build host install of v0.23.0 comes first.

Public repositories not started: blog-w, luminaw-page, luminaw-docs,
okroot-back, okroot-front, okroot-page, okroot-docs, terracore-back,
terracore-front, terracore-page, terracore-docs, mikairo-back, mikairo-front,
mikairo-page, mikairo-docs. Check each repo's visibility before its pass.
