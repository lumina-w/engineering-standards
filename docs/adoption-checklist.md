# Adoption checklist

What to test in each repository to call it adopted. Every item is a flow to
run end to end on GitHub (or a command to run locally), not a file to look
at: a workflow file that exists but never ran proves nothing.

Mark an item `[x]` only after watching it pass, and write where (run URL, PR
number, command output). The record of a repository's adoption lives in that
repository (its adoption PR or issue), not here.

Public repositories run CI on `ubuntu-latest`; private repositories run it on
the self-hosted build and image runners (see [Runner
standard](runner-standard.md)).

## Definition of adopted (every flow repo)

### 1. Agent and git flow text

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

### 2. Enforcement layers

- [ ] Layer 1: `setup.sh` installs the git hooks (from `npm` in a repo with a
  root `package.json`, from the dev container's
  `.devcontainer/install-standards.sh` otherwise); a commit with a bad message
  is rejected locally, and a commit on `dev` is rejected locally.
- [ ] Layer 2: `.claude/settings.json` registers the Claude Code hooks; a
  Claude session cannot commit on `dev` or merge into `stg`/`main`.
- [ ] Layer 3: branch protection on `dev`, `stg` and `main` matches
  [`rules/flow.json`](/rules/flow.json) (`repo-sync.yml` daily check reports
  no drift for the repo).

### 3. Path standard

- [ ] `shared-no-parent-paths.yml` runs on every PR and passes: no
  parent-relative path, no relative import (JavaScript family, stylesheets,
  Python).
- [ ] JavaScript and TypeScript projects map `@/` to `src/` (tsconfig and
  Vite or Vitest) and lint relative imports with `no-restricted-imports`;
  Python projects with ruff ban relative imports (`TID252`).

### 4. Pull request flow into `dev`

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
- [ ] `automerge-dev` arms auto-merge as `lumina-w-automerge[bot]` on a ready PR, skips a draft, a
  fork, a dependency bot and `lumina-w-release[bot]`; the PR merges with a
  merge commit once checks are green.
- [ ] With `.github/CODEOWNERS` from `templates/codeowners/CODEOWNERS`, a PR
  that changes `.github/workflows/` stays blocked with the owner requested as
  reviewer until the owner approves, even with every check green; the
  engineering-standards upgrade PR merges without that review.
- [ ] `update-behind-prs` updates an open PR into `dev` that fell behind
  after another merge, as `lumina-w-automerge[bot]`, so it merges without
  anyone updating the branch.
- [ ] `delete-merged-branches` removes the merged head branch.
- [ ] Claude Code Review comments on a human PR and skips (does not fail) a
  PR opened by `lumina-w-release[bot]`.

### 5. Promotion and release

- [ ] `promote-dev-to-stg` opens or updates the `dev -> stg` PR on its
  schedule and on `workflow_dispatch`, as `lumina-w-automerge[bot]`, and
  merges it only when every check is green.
- [ ] A merge into `stg` or `main` by anyone other than the owner is refused
  (push allowlist), including the Claude GitHub App and `gh pr merge` from an
  agent session.
- [ ] Automatic release ([Release standard](release-standard.md)): `vX.Y.Z-rc.N`
  on `stg`, `vX.Y.Z` on `main`, changelog written, `versions.json` PR opened in
  the docs repo. Planned workflow, not testable yet.

### 6. Delivery (repos with a runtime image)

- [ ] CD on push to `stg` builds the `runtime` image, Trivy passes, the image
  is pushed to GHCR by digest.
- [ ] The deploy job runs on `<product>-vps` only for `stg` and `main`, never
  for a PR (runner group allowlist).
- [ ] With `DEPLOY_ENABLED_STG=true` the stg deploy succeeds and the health
  endpoint answers; with it unset the job skips with a notice.
- [ ] Same for `main` and `DEPLOY_ENABLED_PROD`, run by the owner.

### 7. Container dependencies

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

### 8. AI agents

- [ ] Labeling an issue `dev-ft-ready` starts the dev agent, which opens a PR
  into `dev` from a correctly named branch.
- [ ] Labeling `testing-qa-ready` starts the QA agent.
- [ ] An `### Adoption` release opens the `Adopt engineering-standards vX.Y.Z`
  issue and the dev agent picks it up.

### 9. Release propagation

- [ ] A new engineering-standards release opens `ci(ci): use
  engineering-standards vX.Y.Z` in the repo and it merges by itself (no
  BREAKING section): `merge-release-upgrades.yml` merges it as
  `lumina-w-release` even where `CODEOWNERS` requires the owner's review.
- [ ] An older open upgrade PR is closed as superseded and its branch
  deleted.

### 10. Environment and API reference

- [ ] Hostnames, ports and env files follow
  [Environment standard](engineering-standard/environment-standard.md)
  (`check-environment` is planned; check by hand until then).
- [ ] Backends: committed `openapi.yaml` regenerates without diff and
  `oasdiff` runs against `dev` ([API reference](engineering-standard/api-reference-standard.md)).
  Planned check, not testable in CI yet.

### 11. Runners (public repos)

- [ ] Every CI and PR job uses `ubuntu-latest`; none points at a build or
  image runner (it would queue forever).
- [ ] Fork pull request workflows require approval for all external
  contributors.
