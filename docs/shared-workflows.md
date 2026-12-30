# Shared workflows

Reusable GitHub Actions workflows and actions of the `lumina-w` organization
that enforce this repo's rules or run the product repos' CI/CD. They moved
here from `lumina-w/agents` on 2026-12-05; `agents` keeps only the AI agents
(`dev-agent.yml`, `qa-agent.yml`, `shared-claude-code-review.yml`,
`docs-sync.yml`).

Callers pin a release tag (`lumina-w/engineering-standards/...@vX.Y.Z`). The
`v4` tag of `lumina-w/agents` stays frozen at `v4.21.0`, the last release that
contains these workflows: a caller still on it keeps working, gets no fix from
here, and moves when its own repository adopts this one.

`repo-sync.yml` is the exception: it is not `on: workflow_call` and it runs
in this repo, so it works from here as soon as the `lumina-w-repo-sync` App
credentials are available to this
repo (see [Repo sync](#repo-sync)).

## Contents

<!-- toc -->
- [Catalog](#catalog)
- [Calling a workflow](#calling-a-workflow)
  - [Runner selection (`runner-label`)](#runner-selection-runner-label)
  - [Secrets by workflow](#secrets-by-workflow)
- [Flow workflows](#flow-workflows)
  - [`automerge-dev.yml`](#automerge-devyml)
  - [`automerge-main.yml`](#automerge-mainyml)
  - [`shared-release-main-only.yml`](#shared-release-main-onlyyml)
  - [`shared-release-flow.yml`](#shared-release-flowyml)
  - [`shared-release-image-tags.yml`](#shared-release-image-tagsyml)
  - [`shared-update-behind-prs.yml`](#shared-update-behind-prsyml)
  - [`delete-merged-branches.yml`](#delete-merged-branchesyml)
  - [Release propagation (`propagate-release.yml`)](#release-propagation-propagate-releaseyml)
  - [Identities](#identities)
  - [Repo sync](#repo-sync)
- [Shared CI/CD workflows (`shared-*.yml`)](#shared-cicd-workflows-shared-yml)
  - [`shared-agent-standard.yml`](#shared-agent-standardyml)
  - [`shared-commitlint.yml`](#shared-commitlintyml)
  - [`shared-pr-title.yml`](#shared-pr-titleyml)
  - [`shared-validate-pr-base.yml`](#shared-validate-pr-baseyml)
  - [`shared-promote-dev-to-stg.yml`](#shared-promote-dev-to-stgyml)
  - [`shared-ci-vite-react.yml`](#shared-ci-vite-reactyml)
  - [`shared-codeql.yml`](#shared-codeqlyml)
  - [`shared-security-audit-node.yml`](#shared-security-audit-nodeyml)
  - [`shared-security-audit-python.yml`](#shared-security-audit-pythonyml)
  - [`shared-ci-django.yml`](#shared-ci-djangoyml)
  - [`shared-no-parent-paths.yml`](#shared-no-parent-pathsyml)
  - [`shared-docs-check.yml`](#shared-docs-checkyml)
  - [`shared-gitleaks.yml`](#shared-gitleaksyml)
  - [`shared-cd-docker-publish.yml`](#shared-cd-docker-publishyml)
  - [`shared-ci-astro.yml`](#shared-ci-astroyml)
  - [`shared-lighthouse.yml`](#shared-lighthouseyml)
  - [`shared-release.yml`](#shared-releaseyml)
  - [`shared-ci-design-system.yml`](#shared-ci-design-systemyml)
  - [`shared-release-design-system.yml`](#shared-release-design-systemyml)
- [Actions](#actions)
  - [`start-postgres`](#start-postgres)
- [Versioning](#versioning)
<!-- tocstop -->

## Catalog

| Workflow | Purpose |
|---|---|
| `automerge-dev.yml` | Arms merge-commit auto-merge on every non-draft PR into `dev` (not forks, not dependency bots). |
| `automerge-main.yml` | Arms merge-commit auto-merge on every ready PR into `main` of a main-only repo (no `dev` branch), not forks, not dependency bots; refuses to arm in a flow repo or when `main` has no required checks. |
| `shared-release-flow.yml` | Releases a `dev -> stg -> main` repo: on each push to `stg` a pre-release `vX.Y.Z-rc.N` computed from the titles of the PRs merged into `dev`, on each push to `main` the release `vX.Y.Z` of the last pre-release, then the `chore(release)` PR into `dev`. |
| `shared-release-image-tags.yml` | Gives a release's version tag to the images staging ran: `vX.Y.Z-rc.N` to the `stg` images of that commit, `vX.Y.Z` to the same digests on `main`, without rebuilding. |
| `shared-release-main-only.yml` | Releases a main-only repo on every push to `main`: computes the next version from the titles of the PRs merged since the last `vX.Y.Z` tag, creates the tag and the GitHub release, and optionally moves the major tag. |
| `shared-update-behind-prs.yml` | Updates every open PR that is behind its base after each push to it, and a PR when it is opened, as `lumina-w-automerge`; skips drafts, forks and `no-auto-update`. |
| `delete-merged-branches.yml` | Deletes remote branches whose PR was merged into `dev`, when the branch tip is still the PR head. |
| `shared-agent-standard.yml` | Agent standard rules on each pull request: no added em-dash, and the committed Claude Code hooks match their release and are registered. |
| `shared-commitlint.yml` | Conventional Commits lint of the commits each push introduces. |
| `shared-pr-title.yml` | Conventional Commits lint of the PR title (part of the merge commit message). |
| `shared-validate-pr-base.yml` | Enforces the PR direction `dev -> stg -> main`, and fails while auto-merge is armed on a PR into `stg` or `main`. |
| `shared-promote-dev-to-stg.yml` | Opens or reuses the `dev -> stg` promotion PR and merges it only when every check on it is green, required or not. |
| `shared-ci-vite-react.yml` | Lint, format check, tests and production build for a Vite + React frontend, plus a build-only Docker check. |
| `shared-codeql.yml` | CodeQL analysis for one language, informational by default. |
| `shared-security-audit-node.yml` | `npm audit` or `pnpm audit`, informational by default. |
| `shared-security-audit-python.yml` | `pip-audit` (blocking by default) and `bandit` (informational by default). |
| `shared-ci-django.yml` | Django backend CI: ruff/black lint, pytest against a throwaway PostgreSQL, migration check, Docker build. |
| `shared-gitleaks.yml` | Secret scan of the PR diff or the pushed commits. |
| `shared-docs-check.yml` | Documentation standard checks: tables of contents, links and anchors, external URLs, `.env.example`, documented commands, required files and README data (`CHANGELOG.md` exempt). |
| `shared-no-parent-paths.yml` | Path standard check on every tracked file: no parent-relative path, no relative import in JavaScript-family and stylesheet files, no relative Python import; `allow-parent-path` marks a justified line. |
| `shared-dast-zap.yml` | OWASP ZAP DAST of a deployed URL: `mode: baseline` (passive) or `mode: full` (active, refused unless `non-production: true`), optional Cloudflare bypass header, optional sign-in with the environment's test account (`auth-login-url`) so the scan runs behind the login, findings in an issue. |
| `shared-cd-docker-publish.yml` | Builds a Docker image, scans it with Trivy, pushes it to GHCR and optionally sends a `repository_dispatch`. |
| `shared-ci-node.yml` | pnpm install, lint, type check, tests and build for a Node project that provides those scripts, on the runner or inside its `dev` image (`test-image-target`). |
| `shared-ci-astro.yml` | Astro/pnpm CI: format/lint/typecheck/unit tests, build with a dist size warning, Playwright E2E. |
| `shared-lighthouse.yml` | Lighthouse CI (performance, accessibility, SEO) for pnpm projects. |
| `shared-release.yml` | Creates the tag and the GitHub release of one version, after checking the version, the version file and the changelog section. Implements the release standard of dev-standards. |
| `shared-ci-design-system.yml` | Format, lint, typecheck, unit + SSR coverage, Vite library build, Storybook build, tarball dry-run and Playwright + axe WCAG 2.2 AA audit for `@lumina-w/*-ui` packages. |
| `shared-release-design-system.yml` | Semantic Release and public npm publication (trusted publishing) for `@lumina-w/*-ui` packages, `latest` from `main`, built and released inside the repository's Docker images. |

| Action | Purpose |
|---|---|
| `.github/actions/start-postgres` | Starts a throwaway PostgreSQL server inside the job, replacing `services: postgres` on runners without a Docker daemon. |

## Calling a workflow

The caller lives in the consumer repo's `.github/workflows/`, sets the
triggers and pins an exact release tag of this repo:

```yaml
name: Commit lint
on:
  push:
    branches: ['**']
permissions:
  contents: read
jobs:
  commitlint:
    uses: lumina-w/engineering-standards/.github/workflows/shared-commitlint.yml@v0.12.0
    with:
      runner-label: ubuntu-latest
```

Rules that apply to every workflow:

- **Pin a release tag** (`@vX.Y.Z`), never `@main` or a branch. This repo has
  no moving major tag: while it is `0.x` a minor release can reject what used
  to pass (see "Releasing" in `CONTRIBUTING.md`), so each caller moves to a
  new tag on purpose, by PR (Renovate's `github-actions` manager opens
  those PRs).
- **Triggers belong to the caller.** The workflows only declare
  `workflow_call`.
- **Permissions:** each job here declares its minimum permissions, and the
  caller job must grant at least those (a reusable workflow cannot get more
  than its caller). Exception: `shared-cd-docker-publish.yml` uses the
  caller's.
- **Secrets:** pass them one by one under `secrets:`, or `secrets: inherit`
  (what the `lumina-w/agents` callers do). While a repo still has
  Dependabot, its runs only see the Dependabot secret store, so every secret
  they need must exist there too; Renovate PRs run with the normal Actions
  secrets.
- **Check names** show up as `<caller job> / <job name>`. Moving a repo to a
  shared workflow changes the names, so the required checks of its branch
  protection must be updated in the same change.


### Runner selection (`runner-label`)

Every `shared-*.yml`, `automerge-dev.yml` and
`delete-merged-branches.yml` accept `runner-label`:

| Value | Runs on |
|---|---|
| empty (default) | `ubuntu-latest` |
| a label, e.g. `terracore-vps` | the self-hosted runner with that label |
| a JSON array, e.g. `'["self-hosted", "build", "lumina-w"]'` | a runner that has all those labels |


Each product with a private repo has light build runners
`["self-hosted", "build", "<product>"]` (several slots, 0.5 CPU and 512 MB per
job, rootless container with no Docker daemon, no `sudo` and every capability
dropped) and heavy image runners `["self-hosted", "image", "<product>"]`
(their own Docker engine under sysbox, 2 CPU and 4 GB per job). The private
page, docs and UI repos of every product can share the `web` pool instead
([`docs/runner-standard.md`](runner-standard.md)). A job can only use a build
runner if it needs no `services:`, `container:`, container actions
(`runs: using: docker`) or `apt-get`, and only the tools its image ships.

Light jobs (`shared-pr-title.yml`, `shared-validate-pr-base.yml`,
`shared-commitlint.yml`, `shared-gitleaks.yml`,
`shared-security-audit-python.yml`, `shared-security-audit-node.yml`) take the
build runner through `runner-label`. The `gate` job of `shared-ci-django.yml`,
`shared-ci-vite-react.yml`, `shared-ci-astro.yml` and
`shared-ci-design-system.yml` runs on `light-runner-label`, which defaults to
`runner-label`, so a caller that sends `runner-label` to its image runner can
still keep the gate off the heavy slots. Check names do not change.
`shared-ci-django.yml` (`docker-build`, `test-in-image`),
`shared-ci-vite-react.yml` (`docker-build`, `test-in-image`) and the
`test-in-image` job of `shared-ci-astro.yml`, `shared-ci-design-system.yml`
and `shared-ci-node.yml` send their Docker jobs to `docker-runner-label`
(empty is `ubuntu-latest`); `shared-cd-docker-publish.yml`
takes the image runner through `runner-label`.

### Secrets by workflow

| Workflow | Secret | Required | Use |
|---|---|---|---|
| `automerge-dev.yml` | `AUTOMERGE_APP_PRIVATE_KEY` | yes (since 1.0.0) | Key of the `lumina-w-automerge` App (client id in the organization variable `AUTOMERGE_APP_CLIENT_ID`). Arms auto-merge as that App, which `dev`'s `push_allowlist` admits; the resulting push to `dev` triggers the repo's workflows |
| `automerge-main.yml` | `AUTOMERGE_APP_PRIVATE_KEY` | yes (since 1.0.0) | Same, for main-only `main` |
| `shared-update-behind-prs.yml` | `AUTOMERGE_APP_PRIVATE_KEY` | yes (since 0.36.0) | Updates the PR branches as the `lumina-w-automerge` App, so the new commit triggers the PR's checks (a workflow token push would not) |
| `delete-merged-branches.yml` | none | | Uses the workflow token (`contents: write`) |
| `shared-commitlint.yml` | `STANDARDS_READ_APP_PRIVATE_KEY` | no, until this repo is private | With the organization variable `STANDARDS_READ_APP_CLIENT_ID`, mints a read-only token for this repository and reads it through that token (since 0.28.0) |
| `shared-pr-title.yml` | `STANDARDS_READ_APP_PRIVATE_KEY` | no, until this repo is private | Same |
| `shared-validate-pr-base.yml` | `STANDARDS_READ_APP_PRIVATE_KEY` | no, until this repo is private | Same, for the branch name policy clone (`enforce-branch-name`) |
| `shared-promote-dev-to-stg.yml` | `AUTOMERGE_APP_PRIVATE_KEY` | yes (since 1.0.0) | Opens and merges the promotion PR as the `lumina-w-automerge` App, which `stg`'s `push_allowlist` admits. A PR opened with the workflow token would not trigger the required checks |
| `shared-codeql.yml` | none | | |
| `shared-security-audit-node.yml` | none | | |
| `shared-security-audit-python.yml` | none | | |
| `shared-gitleaks.yml` | `GITLEAKS_LICENSE` | no in the schema, needed in practice | The action requires it for organization repos. It must also exist in the Dependabot secret store |
| `shared-no-parent-paths.yml` | none | | Read-only checkout |
| `shared-docs-check.yml` | none | | Read-only checkout |
| `shared-dast-zap.yml` | `DAST_BYPASS_HEADER` | no, but needed behind Cloudflare | Organization secret. Sent as `X-Lumina-Security-Scan`; each zone's WAF skip rule matches it, so rate limits and Bot Fight Mode let the scanner through |
| | `DAST_AUTH_USERNAME`, `DAST_AUTH_PASSWORD` | yes with `auth-login-url` | Environment secrets of the scanned environment's test account (a non-admin user with seeded data, never a real one). The session token it gets is masked in the log |
| `shared-cd-docker-publish.yml` | `BUILD_ARGS` | no | Secret build args, `KEY=value` per line |
| | `DISPATCH_TOKEN` | no (yes when dispatching to another repo) | Token for the `repository_dispatch` |
| `shared-ci-astro.yml` | none | | |
| `shared-lighthouse.yml` | none | | |
| `shared-release.yml` | none | | Uses the workflow token (`contents: write`) to create the tag and the release |
| `shared-release-flow.yml` | `RELEASE_APP_PRIVATE_KEY` | yes | Key of the `lumina-w-release` App, which opens the `chore(release)` PR into `dev` so its checks run. The tag and the release use the workflow token (`contents: write`) |
| `shared-release-image-tags.yml` | none | | Uses the workflow token (`packages: write`) to add tags in GHCR |
| `shared-release-main-only.yml` | `RELEASE_APP_PRIVATE_KEY` | yes (since 1.0.0) | Key of the `lumina-w-release` App (client id in the organization variable `RELEASE_APP_CLIENT_ID`), which creates the tag and the release, so tag workflows run, and opens the `chore(release)` PR |
| `repo-sync.yml` | `REPO_SYNC_APP_PRIVATE_KEY` | yes | Key of the `lumina-w-repo-sync` App (client id in the organization variable `REPO_SYNC_APP_CLIENT_ID`), which reads and writes branch protection and repo settings on every managed repo with its own API quota |

No workflow here uses a personal token. Each automation has its own GitHub
App, whose token is minted per run and scoped to what it does:
`lumina-w-automerge` (Contents, Pull requests and Workflows: write; Checks and
Actions: read; installed on every repo, token scoped to the calling repo) arms
auto-merge and runs the promotion, and is admitted on `dev`, `stg` and
main-only `main`, never on `main` of a flow repo; `lumina-w-release` creates
release tags and opens the release and upgrade PRs; `lumina-w-repo-sync`
(Administration: write, Contents: read, installed on every repo of
`.github/repo-sync.config.yml`) applies branch protection with its own API
quota. A workflow whose App credentials are missing fails with an explicit
error instead of falling back to another identity. `rules/flow.json` comes
from the checkout, so repo-sync reads no other repo.

## Flow workflows

### `automerge-dev.yml`

Arms merge-commit auto-merge on PRs into `dev` (until v4.16.0 it was a squash). Skips drafts, PRs from forks and
PRs opened by `renovate[bot]` or `dependabot[bot]` (those wait for a person) and by
`lumina-w-release[bot]` (the engineering-standards upgrade PRs, whose auto-merge
`propagate-release.yml` arms with that App, the bypass app of the code owner
review). A PR that changes `.github/workflows/` still waits for the owner's
approval once the repo has `.github/CODEOWNERS` (see `rules/flow.json`
`require_code_owner_reviews`). It only arms the
auto-merge: branch protection holds the merge until the required checks pass,
so `dev` must be protected with required checks. Uses the `lumina-w-automerge`
App token, not the workflow token, so the push to `dev` triggers the repo's workflows. The dev
agent's PRs are drafts until the workflow marks them ready, so the caller must
also trigger on `ready_for_review`. Input: `runner-label` (`''`).

### `automerge-main.yml`

The `automerge-dev.yml` counterpart for main-only repos: arms merge-commit
auto-merge on every ready PR into `main` from a branch of the repo, so no PR
depends on its author arming it. Like `automerge-dev.yml`, it skips fork PRs
(the repos are public), PRs opened by `renovate[bot]` or `dependabot[bot]`
(Renovate merges its own patch and minor updates) and PRs opened by
`lumina-w-release[bot]`, which arms its own release and upgrade PRs. Before arming it checks
two things and fails otherwise: the repo has no `dev` branch (in a flow repo
`main` is merged by the owner, by hand), and `main` has required status checks,
in classic branch protection or a ruleset (without them auto-merge would merge
at once, without CI). The caller uses `pull_request` on `main` (types
`opened`, `reopened`, `ready_for_review`, `synchronize`) and grants
`contents: write` and `pull-requests: write`, and passes
`AUTOMERGE_APP_PRIVATE_KEY`: `main`'s `push_allowlist` admits the
`lumina-w-automerge` App, not the workflow token, so a merge armed with the
workflow token would be refused and leave the PR open.
Input: `runner-label` (`''`).

### `shared-release-main-only.yml`

Implements "Main-only repositories" of the
[release standard](release-standard.md) for the tag and the release. The
caller runs it on `push` to `main`, grants `contents: read` and
`pull-requests: read`, and passes `RELEASE_APP_PRIVATE_KEY`. It fails in a repo with a `dev` branch. On each push it
takes the highest `vX.Y.Z` tag reachable from the pushed commit, lists the PRs
whose merge commits are on the first-parent history since that tag (merged
into `main`), and applies the increment table to their titles and bodies: a
`!` or `BREAKING CHANGE:` is MAJOR, `feat` MINOR, `fix` and `perf` PATCH,
anything else nothing. When an increment applies it creates `vX.Y.Z` and its
GitHub release on the pushed commit, with notes grouped as Breaking, Added,
Fixed and Other. With `move-major-tag: true` it also points `vX` at the new
version (only `lumina-w/agents` does this; its callers pin `v5`). It creates
nothing when no PR is versionable, when the commit already has a version tag,
or when the tag exists; it never moves a version tag. The tag and the
release are created with a `lumina-w-release` App token, so the tag push
triggers the repo's tag workflows. Inputs:
`move-major-tag` (`false`), `dry-run` (`false`), `runner-label` (`''`).
Output: `tag`.

After the release it opens the `chore(release): vX.Y.Z` PR on the branch
`chore/release-vX-Y-Z` and arms auto-merge on it. The PR prepends the version's
section to `changelog-file` (a hand-written `## Unreleased` section becomes the
new version's heading, followed by the generated notes) and sets `"version"`
in `version-file` (and in `package-lock.json` next to a `package.json`). It is
opened with the same `lumina-w-release` App token. The PR's title is a `chore`, so its merge
releases nothing. Inputs: `changelog-file` (`'CHANGELOG.md'`, empty skips),
`version-file` (`'package.json'`, empty skips). Output: `release-pr`.

### `shared-release-flow.yml`

Implements "Automatic release" of the [release standard](release-standard.md)
in a `dev -> stg -> main` repository. Caller:

```yaml
name: Release

on:
  push:
    branches: [stg, main]

permissions: {}

jobs:
  release:
    permissions:
      contents: write
      pull-requests: read
    uses: lumina-w/engineering-standards/.github/workflows/shared-release-flow.yml@vX.Y.Z
    secrets:
      RELEASE_APP_PRIVATE_KEY: ${{ secrets.RELEASE_APP_PRIVATE_KEY }}

  # Only in a repository that publishes images with shared-cd-docker-publish.yml.
  images:
    needs: release
    if: needs.release.outputs.tag != ''
    permissions:
      contents: read
      packages: write
    uses: lumina-w/engineering-standards/.github/workflows/shared-release-image-tags.yml@vX.Y.Z
    with:
      tag: ${{ needs.release.outputs.tag }}
```

On a push to `stg` it lists the PRs merged into `dev` that the pushed commit
contains and the latest stable `vX.Y.Z` tag does not, applies the increment
table to their titles and bodies, and publishes `vX.Y.Z-rc.N` (the next `N`
of that version) as a pre-release that is never "latest". Before the first
`1.x` release the version is `1.0.0`. On a push to `main` it publishes
`vX.Y.Z`, the version of the last pre-release the commit contains, and fails
when versionable changes reached `main` with no pre-release, or with one for
a lower version: `main` never ships what `stg` did not run. It creates
nothing when no PR is versionable or the commit already has a version tag.
The tag and the release use the workflow token; after the release on `main`,
the `lumina-w-release` App opens `chore(release): vX.Y.Z` into `dev` with the
changelog section and the version file, which `automerge-dev.yml` merges.
Inputs: `dry-run` (`false`), `runner-label` (`''`), `changelog-file`
(`'CHANGELOG.md'`, empty skips), `version-file` (`'package.json'`, a JSON
file with a `version` field or a `pyproject.toml`; empty skips), `components`
(`''`) and `product-manifest` (`''`). Outputs: `tag`, `release-pr`,
`image-tags`.

In a monorepo ([Monorepo Standard](engineering-standard/monorepo-standard.md))
the caller passes `components`, a JSON array with one entry per component:

```yaml
    with:
      product-manifest: docs/versions.json
      components: >-
        [{"name": "api", "paths": ["api/"], "version-file": "api/pyproject.toml",
          "changelog": "api/CHANGELOG.md", "images": ["ghcr.io/lumina-w/okroot-api"]},
         {"name": "web", "paths": ["web/"], "version-file": "web/package.json",
          "changelog": "web/CHANGELOG.md", "images": ["ghcr.io/lumina-w/okroot-web"]},
         {"name": "ui", "paths": ["ui/"], "version-file": "ui/package.json"},
         {"name": "page", "paths": ["page/"], "version-file": "page/package.json"},
         {"name": "docs", "paths": ["docs/"], "version-file": "docs/package.json"}]
```

Each component is computed on its own from the PRs that changed a file under
its `paths`, with tags `<name>-vX.Y.Z-rc.N` and `<name>-vX.Y.Z`; `changelog`
defaults to `<first path>/CHANGELOG.md`. A merge commit whose PR number does not
exist in the repo (imported history of the repos it was built from) is left
out with a warning. A component gets a new pre-release
on `stg` only when a PR touched it since its last one. `tag` lists every
created tag separated by spaces, one release PR carries every changelog,
version file and the manifest, and `image-tags` is the matrix for the image
job:

```yaml
  images:
    needs: release
    if: needs.release.outputs.image-tags != '[]'
    strategy:
      matrix:
        include: ${{ fromJSON(needs.release.outputs.image-tags) }}
    permissions:
      contents: read
      packages: write
    uses: lumina-w/engineering-standards/.github/workflows/shared-release-image-tags.yml@vX.Y.Z
    with:
      tag: ${{ matrix.tag }}
      images: ${{ matrix.images }}
```

The images get their version tags from
[`shared-release-image-tags.yml`](#shared-release-image-tagsyml), the second
job of the caller.

### `shared-release-image-tags.yml`

Implements point 5 of "Automatic release" in the
[release standard](release-standard.md). Called after
`shared-release-flow.yml` with its `tag` output, it tags the images the `stg`
CD pushed as `<image>:<stg-tag-prefix>-<sha>`:

- for `vX.Y.Z-rc.N`, the images of the `stg` commit that pre-release is on.
  The CD build of the same push may still be running, so it waits up to
  `wait-minutes` for them;
- for `vX.Y.Z`, the images of the commit of the last `vX.Y.Z-rc.N`, so
  production gets exactly the digest staging ran. Nothing is rebuilt.

A monorepo tag carries its component (`api-v1.4.0-rc.1`); the caller passes
only that component's images.

`docker buildx imagetools create` adds the tag to the existing manifest. A
version tag that already points at another digest is never moved: the run
fails. The caller job grants `contents: read` and `packages: write`. Inputs:
`tag` (required), `images` (one GHCR image per line, `''` is the repository
image), `stg-tag-prefix` (`'stg'`), `wait-minutes` (`30`), `timeout-minutes` (`40`,
the job timeout, kept above `wait-minutes`), `runner-label` (`''`). Output: `tagged`.

A production deploy that should run the released digest reads it from
`<image>:vX.Y.Z`; the `main-<sha>` image the `main` CD builds stays for
repositories that have not moved their deploy to the version tag.

### `shared-update-behind-prs.yml`

Branch protection requires a PR to be up to date with its base before it
merges, so every merge leaves the other open PRs `BEHIND` and their auto-merge
waits. This workflow presses "Update branch" for them: on `push` to the base
it updates every open PR into it that is behind, and on `pull_request`
(`opened`, `reopened`, `ready_for_review`) it updates that PR. It merges the
base into the PR branch as the `lumina-w-automerge` App, so the new commit
triggers the PR's checks and the armed auto-merge carries on. Drafts, fork
PRs and PRs labelled `no-auto-update` are skipped; a conflict is left for a
person, with a warning and a row in the run summary. Input: `runner-label`
(`''`). Caller (`main` instead of `dev` in a main-only repo):

```yaml
name: Update behind PRs

on:
  push:
    branches: [dev]
  pull_request:
    branches: [dev]
    types: [opened, reopened, ready_for_review]

permissions: {}

concurrency:
  group: update-behind-prs-${{ github.event.pull_request.number || github.ref_name }}
  cancel-in-progress: true

jobs:
  update:
    uses: lumina-w/engineering-standards/.github/workflows/shared-update-behind-prs.yml@vX.Y.Z
    secrets:
      AUTOMERGE_APP_PRIVATE_KEY: ${{ secrets.AUTOMERGE_APP_PRIVATE_KEY }}
```

### `delete-merged-branches.yml`

Deletes remote branches whose PR was merged into `base_branch` (`dev` by
default), only when the branch tip is still the PR head (a reused branch name
with new commits is kept). Never deletes `dev`, `stg`, `main`, the default
branch, protected branches or branches with an open PR. Inputs: `dry_run`
(`false`), `base_branch` (`dev`), `runner-label` (`''`). Callers schedule it every 12 hours because
"Automatically delete head branches" is not reliable with auto-merge.

Branch-name validation can be enabled in `shared-validate-pr-base.yml` using
`enforce-branch-name: true` and `dev-standards-ref` (this public repo is
cloned over HTTPS, with no key). It applies only to work branches targeting
`dev`, reads allowed prefixes and exemptions from `rules/flow.json`, and leaves
promotion and conflict-resolution branches to the existing direction check.
The input defaults to false for existing callers; update and test each caller
before enabling it in branch protection.

### Release propagation (`propagate-release.yml`)

Like repo sync, it runs in this repo and reaches across the organization.
`release.yml` dispatches it after every release (`gh workflow run
propagate-release.yml --ref vX.Y.Z -f tag=vX.Y.Z` re-runs it). For every repo
in `.github/repo-sync.config.yml` that already calls this repo's workflows, on
`dev` (flow repos) or `main` (main-only repos):

1. **Upgrade.** It rewrites every
   `lumina-w/engineering-standards/.github/...@<ref>` in `.github/workflows` to
   the new tag (never downgrading a newer ref, never touching other repos'
   refs) and opens `ci(ci): use engineering-standards vX.Y.Z` on
   `chore/engineering-standards-vX-Y-Z`, with the release notes. The same PR
   also:

   | File | Change |
   |---|---|
   | `.agents/agent-standard.md` | Recopied from the tag's `docs/agent-standard.md`; created when missing |
   | `.claude/shared-git-flow.md` | Recopied from the tag's `docs/claude-git-flow.md`, where it exists |
   | `renovate.json` | The Renovate preset pinned to the tag (forward only); created from `templates/renovate/` when missing |
   | `.devcontainer/install-standards.sh` | `STANDARDS_REF` moved to the tag (forward only), where the file exists |
   | `.github/dependabot.yml` | Deleted: Renovate replaces it |
 When the
   upgrade reaches 1.0.0 or later it also adapts the `secrets:` of every job
   that calls this repo to the 1.0.0 contract: it drops `PROMOTE_TOKEN`,
   `DEV_STANDARDS_DEPLOY_KEY` and `BRANCH_PROTECTION_TOKEN` and adds
   `AUTOMERGE_APP_PRIVATE_KEY` (auto-merge, promotion, update-behind) or
   `RELEASE_APP_PRIVATE_KEY` (main-only release) where missing; a job with
   `secrets: inherit` is left alone. Auto-merge is armed unless the upgrade is
   breaking: the release's changelog section says `BREAKING`, or the repo's
   refs cross a major version. A breaking upgrade waits for review. In a repo whose `CODEOWNERS` requires the
   owner's review on `.github/workflows/`, auto-merge waits for that review
   even though `lumina-w-release` is its bypass app: GitHub honours the
   bypass only when the app merges the PR itself. `merge-release-upgrades.yml`
   does that: `release.yml` dispatches it right after each release with
   `wait-minutes: 45` (a pass every 2 minutes while a PR waits for checks),
   and a 20-minute schedule backs it up: it merges each non-breaking upgrade PR of
   `lumina-w-release[bot]` once every check is green, after updating a branch
   that is behind, and skips any PR whose diff is more than those changes:
   refs changing version, copies equal to the tag's source, a `renovate.json`
   equal to the pinned template, and the Dependabot deletion. Open `chore/engineering-standards-v*` PRs of an
   older release in the same repo are closed with a comment and their
   branches deleted; PRs of a newer release are left alone.
2. **Adoption.** When the release's changelog section has an `### Adoption`
   subsection, it adds that text as the `vX.Y.Z` section of the repo's single
   open issue `Adopt engineering-standards` (label `dev-ft-ready`, created if
   missing), and folds any other open adoption issue, including the older
   per-release ones, into it before closing them. Every release folds stray
   adoption issues, even one without `### Adoption`, so a repo never carries
   more than one. The dev agent
   of `lumina-w/agents` applies the new features as they fit the repo, in a
   PR to its base branch. A repo without the agent caller (`claude.yml`)
   keeps the issue for a person.
   The dev agent only acts on it when `lumina-w-release[bot]` is listed in
   the organization variable `AGENT_TRUSTED_BOTS`: its trigger guard ignores
   labels set by any other bot.

3. **Global instructions.** It sends the `engineering-standards-release`
   `repository_dispatch` event to `wavival/wavival-coding-config`, in the
   owner's personal account (with the `lumina-w-release` token minted for
   that account), whose
   `sync-instructions.yml` copies `docs/claude-instructions.md` into its
   `claude/CLAUDE.md` right away instead of at its next daily run. That PR
   (`chore/sync-global-instructions`, opened by `lumina-w-release[bot]`) is
   merged by `merge-release-upgrades.yml` once green, only while it touches
   nothing but `claude/CLAUDE.md`: automerge leaves this app's PRs alone. Until that copy matches, its required `verify` check blocks the
   upgrade PR there.

It works only through the GitHub API with a `lumina-w-release` App token
(`contents`, `pull-requests`, `issues` and `workflows`: write; GitHub refuses
changes to `.github/workflows` without `workflows`). A re-run reuses the
branch, PR and issue it already opened. The run summary lists every repo,
whether it uses this repo, how many files changed, the PR and issue, and the
superseded PRs it closed.
Inputs: `tag` (required), `repos` (comma-separated subset), `dry-run`.

### Identities

Every automation acts as its own identity. A check or rule that lets one of
them through names it here.

| Identity | What it does | Never does |
|---|---|---|
| `wavival` (owner) | Reviews code owner paths, merges into `stg` and `main` of the flow repos | n/a |
| `lumina-w-automerge` App | Arms auto-merge on PRs into `dev` and into `main` of main-only repos; promotes `dev` to `stg` | Open PRs, merge into `stg` or `main` of flow repos |
| `lumina-w-release` App | Tags releases; opens and merges the upgrade PRs and the instructions sync; bypass app of the code owner review | Merge any PR it did not generate |
| `lumina-w-repo-sync` App | Applies branch protection, repo settings, About and custom properties | Write code |
| `lumina-w-scheduler` App | Dispatches the daily repo-sync dry run and the hourly `merge-release-upgrades.yml` from the host timers ([schedulers/dispatch](/schedulers/dispatch/README.md)); "Actions: read and write" on this repository only | Anything but starting workflows |
| `luminaw-agents` App and `claude` (Claude GitHub App) | Dev and QA agents: open PRs from issues | Merge, arm auto-merge |
| `renovate[bot]` | Dependency updates; arms its own `renovate/auto-*` PRs through automerge | Touch the engineering-standards workflow refs |
| `dependabot[bot]` | None: replaced by Renovate, its config is deleted by the upgrade PR | n/a |

Claude Code Review (`lumina-w/agents`) reviews human and agent PRs and skips
the generated ones (`renovate[bot]`, `dependabot[bot]`,
`lumina-w-release[bot]`); a skipped job satisfies a required check.

### Repo sync

The one workflow here that is not `on: workflow_call`: it runs directly in
this repo, applied on every release tag push (or by a person through
`workflow_dispatch`), and reaches
across the organization instead of being called by a single caller. It reads
`rules/flow.json` from its own checkout, at the ref it is dispatched from
(dispatch it from a release tag: `gh workflow run repo-sync.yml --ref
vX.Y.Z`), and, for
every repo listed in `.github/repo-sync.config.yml` (the product, docs and OS
repos: `terracore-{back,front,page,docs}`, `okroot` (monorepo),
`mikairo-{back,front,page,docs}`, `luminaw-{page,docs,os-back,os-front}` and
`blog-w`),
applies its branch protection (required checks, the up-to-date requirement,
review count, deletion/force-push) and its repo-level settings: the default
branch (the first branch of `flow.json`'s chain, `dev`, which scheduled
callers and Dependabot run from), `delete_branch_on_merge`, the allowed
merge methods and `allow_auto_merge` (on when a branch of `flow.json` has
`auto_merge.enabled`, which `automerge-dev.yml` needs).

API budget: release.yml dispatches it with `scope: metadata` when a release
changes only `rules/repo-metadata.json` (About, topics, vulnerability
reporting and custom properties, no protection), and `scope: all` otherwise.
GETs go through an ETag cache kept between runs (an unchanged resource answers
304 and does not count against the App's hourly quota), workflow files are
read once per blob, and a run that hits the quota waits for the reset instead
of failing. There is no run on pushes to `main`.

For every managed repo, flow or main-only, it also applies
`rules/repo-metadata.json`: the About description, website and topics, private
vulnerability reporting, and the custom properties `product`, `kind`, `flow`
and `lifecycle`. A repo with no entry there fails the run. Custom properties
need the organization schema and the App's "Custom properties" permission;
until both exist the summary reports them as skipped and the run does not
fail. The daily dry run reports description, website, topics and private
vulnerability reporting that differ as drift; custom properties only as a
note.

`personal_repos` in the same config file lists flow repos that stay in the
owner's personal account, written `owner/name` (`wavival/wavival.dev`,
`wavival/nullbreach`, `wavival/wavival-os`). An `owner/name` entry of
`main_only_repos` (`wavival/wavival-coding-config`) is a main-only repo of
that account, and everything below applies to it too:

- They must share one owner, where the `lumina-w-repo-sync` App is installed
  for them: repo-sync mints a second token for that installation and fails if
  it cannot.
- Same settings and protection as the other flow repos, without the push
  allowlist, the review bypass for apps and the custom properties
  (organization-only features). Their About is not managed and they need no
  entry in `rules/repo-metadata.json`.
- A later step copies the organization's shared Actions secrets and variables
  into them (`AUTOMERGE_APP_*`, `RELEASE_APP_*`, `STANDARDS_READ_APP_*`,
  `NPM_PACKAGES_TOKEN`, `CLAUDE_CODE_OAUTH_TOKEN`, `AGENT_TRUSTED_BOTS`) on
  the runs that write the protection. A dry run lists what it would copy; a
  value this repo cannot see is reported and never written empty.
- After rotating one of them in the organization, dispatch repo-sync with
  `dry_run` false to copy it.
- A secret outside that list (`GITLEAKS_LICENSE`) is never copied: the owner
  sets it on the personal repo by hand.
- `propagate-release.yml` and `merge-release-upgrades.yml` cover them too,
  with a `lumina-w-release` token minted for the same account.
- Their callers pass every secret by name (`AUTOMERGE_APP_PRIVATE_KEY: ${{
  secrets.AUTOMERGE_APP_PRIVATE_KEY }}`), never with `secrets: inherit`:
  GitHub only inherits secrets into reusable workflows of the same
  organization or enterprise, so an inherited secret arrives empty and a
  required one fails the run with "Secret ... is required, but not provided
  while calling" (wavival/nullbreach#81).

`main_only_repos` in the same config file lists the repos with no `dev` or
`stg` (`agents`, `engineering-standards`, `wavival/wavival-coding-config`,
`w-ui`, `mikairo-ui`, `.github`). For them it applies `rules/main-only.json` instead:
`main` as the default branch, merge commits only, auto-merge allowed, and
`main` protected (pull request with no approvals, administrators included, up
to date before a merge, no force push or deletion). Required checks on `main`
are the shared title, commit, secret scan and audit checks its workflows
call, plus the checks it already requires that the policy does not manage. A
main-only repo is protected even when it calls no shared workflow. A repo
listed in both lists fails the run. When this repo's own workflows are read,
the `shared-*.yml` definitions and `repo-sync.yml` are skipped: they name
every check without calling any.

`extra_required_checks` in the same config file adds, per repo and branch, a
repo's own jobs that `flow.json` does not list (today `mikairo-back`'s
`Types, Redis tests and coverage` and `Deploy scripts (...)` on `dev`). They
are added to the checks of a branch that repo-sync protects, never to a
skipped one, and a name `flow.json` manages is ignored there. A personal
repo is keyed `owner/name`, as it is listed.

Detection, not assumption: for each repo and branch it reads that branch's
own `.github/workflows/*.yml` and checks which shared workflows
(`shared-ci-*.yml`, the `mikairo-front` and product-local reusable CI callers,
`shared-gitleaks.yml`, `shared-commitlint.yml`,
`shared-pr-title.yml`, `shared-validate-pr-base.yml`,
`shared-security-audit-*.yml`, `shared-codeql.yml`) it actually calls. Only
the required checks whose shared workflow is wired up there are set as
required; a branch with none wired up yet is left untouched, matching
`flow.json`'s own `required_checks_note`. `dev`, `stg` and `main` can be at
different points of the migration, so each branch is checked on its own, and
each looks up its own required-checks list (`dev`'s is a superset of `stg`'s
and `main`'s, since `dev-standards` 0.5.0). When the policy declares
`required_baseline_checks`, the sync skips an entire branch if any baseline
check is not detected, so it never applies a partial baseline.

Referencing a shared workflow is not enough for `analyze / analyze`: a caller
can gate its `codeql.yml` to `workflow_dispatch` only (no GitHub Advanced
Security on a private repo, see `shared-codeql.yml` below), where the
`analyze` job never runs on a pull request. Requiring that check there would
leave it permanently unresolved. So that marker also requires an active,
uncommented `pull_request:` trigger in the workflow text; a
`workflow_dispatch`-only caller like terracore-page's is correctly left out.

Before writing `required_status_checks`, it reads the branch's current
protection. A check already required there is kept only if `flow.json` has
never heard of it (a repo's own native CI, before it migrates to a
`shared-ci-*.yml`); a check `flow.json` does manage, but that this branch's
current list no longer requires, is dropped, since `flow.json` is the single
source for every context it can produce. This is what actually removes
`pr-title`, `commitlint` and `gitleaks` from `stg` and `main`'s required
checks once a repo has run this against `dev-standards` 0.5.0 or later.

When the selected policy has `require_pull_request: true`, the protection
payload requires a pull request even if zero approvals are required. The
`enforce_admins` policy value is applied when present; with older policy tags,
the existing branch value is preserved. If an older policy lacks
`require_pull_request` and the branch already has a PR rule, the branch is
skipped rather than removing that rule. Preview the exact payload with a dry
run and verify GitHub accepts it before applying it to more repositories.

Inputs: `repos` (comma-separated subset of the config, `''` for all),
`dry_run` (`true`). Until it moved here it read `flow.json` from this repo
through a `dev_standards_ref` input; the dispatch ref replaces it.

**Daily drift check.** A schedule (`0 12 * * *`, 07:00 in Bogotá) runs the
same plan as a dry run for every repo in the config, against `rules/flow.json`
of the latest release tag (not `main`), and compares the plan with what each
repo has now: repo settings (default branch, delete head branches, auto-merge,
merge methods) and, per protected branch, required checks, the up-to-date
requirement, `enforce_admins`, the PR rule and approvals, the push allowlist
(`push_allowlist`, applied as the protection's `restrictions`), deletions and
force pushes. Branches the plan skips (shared workflows not wired up yet) are not
drift. The result goes to one issue in this repo, `repo-sync: drift detected`:
created or updated while something differs, closed with a comment when
nothing does. The schedule never writes to a managed repo. It uses the same
App token (or fallback) as any run.

**Change check.** The same dry run also starts at once, without waiting for
the schedule, on a push to `main` that touches `rules/flow.json`,
`rules/main-only.json`, `.github/repo-sync.config.yml` or `repo-sync.yml`. It
compares against `main`'s policy and only writes the drift to the run
summary, since that policy is not released yet. Review it before releasing.

**Release apply.** Every release tag push (`vX.Y.Z`) applies that tag's
policy to every managed repo, with no dry run (owner decision of
2026-12-05). This repo's own `release.yml` creates its tags with the workflow
token, which starts no tag workflow, so it dispatches repo-sync from the new
tag itself, and since 0.30.1 only when the release changes `rules/`,
`.github/repo-sync.config.yml` or `repo-sync.yml` (a full apply reads every
branch of every repo, and six releases in 30 minutes spent the App's hourly
quota). A consumer-side change the plan depends on, such as a new
`.github/CODEOWNERS`, is applied by the next policy release or a manual
dispatch, and the daily dry run reports it as drift until then; a tag pushed by a person or another token starts it through the
tag push. A manual dispatch with `dry_run: false` still
applies it on demand. A dry run never calls a write API:
it only prints, per repo and branch, the exact protection payload it would
send, or why a branch was skipped, to the run summary. Review that output
before a real run, and scope `repos` to one repo for the first one.

## Shared CI/CD workflows (`shared-*.yml`)

Each one replaces logic that used to be copied in every product repo. The
"Origin" line names the per-repo file it came from.

Third-party actions are pinned: `actions/checkout@v7`,
`actions/setup-node@v7`, `actions/setup-python@v7`, `pnpm/action-setup@v6.1.0`,
`docker/build-push-action@v7`, `docker/login-action@v4`,
`docker/metadata-action@v6`, `github/codeql-action@v4`,
`gitleaks/gitleaks-action@v3`,
`peter-evans/repository-dispatch@v4`, `treosh/lighthouse-ci-action@v12`,
`actions/upload-artifact@v7`, `actions/github-script@v8` and `aquasecurity/trivy-action` by commit SHA
(v0.36.0).

### `shared-agent-standard.yml`

The server-side half of the agent standard hooks, so a change that skipped
them (a commit with `--no-verify`, an agent without Claude Code, an edit in the
GitHub UI) cannot merge. Call it on `pull_request` and make both jobs required.

- `em-dash`: no line the pull request adds contains U+2014. Lines that were
  already there do not fail it.
- `claude-hooks`: `.claude/standards/README` names the release the hooks come
  from; every file in `.claude/standards/` must be identical to that tag, every
  hook of `claude-hooks/settings.json` must be there, and each must be
  registered in `.claude/settings.json`. The upgrade PR of each release keeps
  them current.

```yaml
on:
  pull_request:
jobs:
  agent-standard:
    uses: lumina-w/engineering-standards/.github/workflows/shared-agent-standard.yml@v4.0.0
```

The scripts are inline, so a repository cannot weaken the check by editing a
file of its own.

### `shared-commitlint.yml`

Origin: `commit-lint.yml`. Lints the commits each push introduces
(`before..after`; a new branch, or a force push whose `before` is not an
ancestor, lints the commits no other branch contains) against the caller
repo's `.commitlintrc.json`. It runs `@commitlint/cli` directly instead of a
container action, so it also runs on the ephemeral self-hosted runners.

Commits authored by a dependency bot, `renovate[bot]` or `dependabot[bot]` (git
author name), are linted without the header length rules the resolved config
defines, the same exemption `shared-pr-title.yml` gives their PR titles. That
covers the commits on the bot's branches and the merges of its PRs, whose
author is also the bot. The job writes `.commitlintrc.bot-commits.json` next
to the config, extending it and turning off only those rules; type, scope and
the rest still apply, so a title like `Bump the ... group` or a `deps-dev`
scope still fails. A push with no bot commit is linted in one
commitlint run over the range; a push with one is linted commit by commit,
each against the config that applies to it. The git author name can be set by
anyone who pushes, so the exemption is only as strong as the header length
rule it relaxes: it never skips type, scope or any other rule.

- Caller trigger: `push: branches: ['**']`
- Permissions: `contents: read`
- Check: `Conventional Commits`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `config-file` | string | `.commitlintrc.json` | commitlint config of the repo. The job fails if the file is missing |
| `install-dependencies` | boolean | `false` | `true` runs `npm ci` first, for an `extends` that names a package from the repo's `package.json` (`@lumina-w/dev-standards`). Fits a repo that already has a `package.json` for other reasons |
| `dev-standards-ref` | string | `''` | A `dev-standards` tag (`v0.3.0`). Clones it straight into the scratch install so `extends: ["@lumina-w/dev-standards/commitlint"]` resolves with no change to the consumer's own `package.json`. Prefer this for a new consumer; ignored when `install-dependencies` is `true` |
| `node-version` | string | `'22'` | Node used to install and run commitlint |
| `commitlint-version` | string | `'21'` | Major version of `@commitlint/cli` (and `@commitlint/config-conventional` without `install-dependencies`) |

| Secret | Required | Use |
|---|---|---|
| `STANDARDS_READ_APP_PRIVATE_KEY` | no, until this repo is private | Key of the read-only `lumina-w-standards-read` App; with the `STANDARDS_READ_APP_CLIENT_ID` organization variable it reads this repository through an App token |

### `shared-pr-title.yml`

Origin: `pr-title.yml`. PRs land with a merge commit that carries the title
on the base branch; it is linted with the same `.commitlintrc.json`. The title
is passed through the environment, never interpolated into the script.

PRs opened by `renovate[bot]` or `dependabot[bot]` (the PR author) are linted without the header
length rules the resolved config defines: `header-max-length`, and
`header-max-length-no-pr-suffix` in repos that extend `@lumina-w/dev-standards`.
The bot writes those titles and they often pass 72 characters (okroot-page's
Dependabot group bumps reach 78). The job writes `.commitlintrc.bot-title.json` next
to the config, extending it and turning off only those rules, so type, scope and
the rest still apply. PRs opened by anyone else are linted as is.
`shared-commitlint.yml` gives the bots' commits the same exemption.

- Caller trigger: `pull_request: types: [opened, edited, synchronize, reopened]`
- Permissions: `contents: read`
- Check: `PR title (Conventional Commits)`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `config-file` | string | `.commitlintrc.json` | commitlint config of the repo |
| `node-version` | string | `'22'` | Node used to install commitlint |
| `commitlint-version` | string | `'21'` | Major version of `@commitlint/cli` and `@commitlint/config-conventional` |
| `install-dependencies` | boolean | `false` | `true` runs `npm ci` and lints from the repo root, for an `extends` that names a package of the repo. Only adds `@commitlint/cli`, without touching `package.json` |
| `dev-standards-ref` | string | `''` | A `dev-standards` tag (`v0.3.0`). Clones it straight into the scratch install so `extends: ["@lumina-w/dev-standards/commitlint"]` resolves with no change to the consumer's own `package.json`. Prefer this for a new consumer; ignored when `install-dependencies` is `true` |

| Secret | Required | Use |
|---|---|---|
| `STANDARDS_READ_APP_PRIVATE_KEY` | no, until this repo is private | Key of the read-only `lumina-w-standards-read` App; with the `STANDARDS_READ_APP_CLIENT_ID` organization variable it reads this repository through an App token |

### `shared-validate-pr-base.yml`

Origin: `validate-pr-base.yml`. A PR into `stg` must come from `dev`, a PR
into `main` must come from `stg`, and no other base is allowed. The exception
is a conflict-resolution branch whose tree matches the expected head exactly.

On a PR into `stg` or `main` it also fails while auto-merge is armed on the
PR (the event payload carries that state): only the owner merges into `stg`
and `main`, by hand (`rules/flow.json`). Since the check is required there,
the failure holds the PR while its other checks are still running. Add
`auto_merge_enabled` to the caller's types so it runs the moment auto-merge is
armed; a PR whose checks are already green when auto-merge is armed merges at
once, which only the Claude Code guard and the owner's own discipline stop.

- Caller trigger: `pull_request: types: [opened, edited, synchronize, reopened, auto_merge_enabled]`
- Permissions: `contents: read`
- Check: `PR base must follow dev -> stg -> main`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |

### `shared-promote-dev-to-stg.yml`

Origin: `promote-dev-to-stg.yml`. Opens or reuses the promotion PR, waits for
every one of its checks and merges it only when all of them are green. One
promotion at a time per branch pair. It refuses any pair but `dev -> stg`:
`main` is only ever merged by the owner, by hand.

Merge condition (since 0.11.0): every check on the PR head, required or not,
has passed or was skipped; every required check has reported; and the head did
not move while waiting (the merge uses `--match-head-commit`). After the
required checks, it watches all checks again until their number stops growing,
so a workflow that starts late is not missed. A failed, cancelled, timed-out or
pending check leaves the PR open, with the checks that are not green in the
log, and the next scheduled run tries again. There is no auto-merge fallback:
GitHub's auto-merge waits only for the required checks. Before 0.11.0 it waited
only for the required checks and fell back to auto-merge.

It merges with a merge commit by default, which keeps the source branch's
history on the target. Until v4.7.0 the default was `squash`, which dropped
that history: every later edit to lines a promotion had carried conflicted on
the next promotion PR, and GitHub runs no checks on a conflicting PR
(terracore-back#187, terracore-back#196). The repo must allow merge commits.

- Caller trigger: `schedule` (today `0 10 * * *`) and `workflow_dispatch`
- Permissions: `contents: read`, `pull-requests: write`, `checks: read`, `statuses: read`, `actions: read`
- Secrets: `AUTOMERGE_APP_PRIVATE_KEY` (the `lumina-w-automerge` App), required

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `source-branch` | string | `dev` | Branch that is promoted |
| `target-branch` | string | `stg` | Target branch |
| `merge-method` | string | `merge` | `merge`, `squash` or `rebase` |
| `timeout-minutes` | number | `60` | Job time limit |

### `shared-ci-vite-react.yml`

Origin: the `lint-build-test` and `docker-build` jobs of terracore-front's
`ci.yml` (identical on `dev`, `stg` and `main`). `lint-build-test` installs
with `npm ci` and runs the format check, lint, tests and the production build
in that order. `docker-build` only builds the image, without pushing it, to
catch a broken Dockerfile before merge. It uses Buildx and the layer cache
scope `cd-image` that `shared-cd-docker-publish.yml` also uses, so an
unchanged lockfile reuses the dependency layer ([container dependencies
standard](https://github.com/lumina-w/engineering-standards/blob/main/docs/engineering-standard/container-dependencies-standard.md)).

`docker-build` always runs on `ubuntu-latest` and ignores `runner-label`: the
organization's self-hosted runners are rootless containers with no Docker
daemon inside the job (see [Runner selection](#runner-selection-runner-label)),
so `docker/build-push-action` cannot run there at all.

- Caller trigger: the repo's CI (`pull_request`/`push`)
- Permissions: `contents: read`
- Secrets: `NPM_PACKAGES_TOKEN` (optional; configures `@lumina-w` GitHub Packages read access in `lint-build-test` and passes BuildKit secret `npm_token` to `docker-build`)
- Checks: `Lint, build & test`, `Docker build (frontend)` and `gate` (green only when both of the above are, so branch protection can require one name regardless of stack)

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label for `lint-build-test` only |
| `node-version` | string | `"20.x"` | Node version for `lint-build-test` |
| `context` | string | `'.'` | Docker build context for `docker-build` |
| `dockerfile` | string | `''` | Dockerfile path from the repo root, for `docker-build`. Empty uses `<context>/Dockerfile` |
| `timeout-minutes-test` | number | `15` | Time limit of `lint-build-test` |
| `timeout-minutes-docker` | number | `15` | Time limit of `docker-build` |
| `node-version-file` | string | `''` | File with the Node version (`.nvmrc`), from the root. Set: `docker-build` and `test-in-image` pass its content as the `NODE_VERSION` build argument |
| `build-args` | string | `''` | Non-secret build arguments, `KEY=value` per line, added to `NODE_VERSION` for every image build |
| `test-image-target` | string | `''` | Dockerfile stage with the dependencies, the test tooling and the source (`dev`). Set: the host jobs are skipped and `test-in-image` (check `Checks (in image)`) builds that stage with the layer cache and runs `test-commands` inside it |
| `test-commands` | string | format check, lint, test, build with `pnpm` | Shell run inside the test image, from its working directory |

```yaml
jobs:
  ci:
    uses: lumina-w/engineering-standards/.github/workflows/shared-ci-vite-react.yml@v0.12.0
    with:
      runner-label: '["self-hosted", "build", "lumina-w"]'
```

### `shared-codeql.yml`

Origin: `codeql.yml` (terracore-*). CodeQL for one language. What happens
when something fails depends on `blocking` and on the step:

- `Perform CodeQL Analysis` (analysis and SARIF upload) has
  `continue-on-error: ${{ !inputs.blocking }}`. With `blocking: false` (the
  default, terracore-back and terracore-front) a failure there, such as
  "Code Security must be enabled for this repository to use code scanning" on
  a private repo without it, leaves the `analyze` check green.
- With `blocking: true` the same failure turns the check red. terracore-page
  passes `blocking: true`. Its only run, by hand on 2026-09-25, failed in that
  step with that error.
- Checkout and `Initialize CodeQL` have no step-level `continue-on-error`. A
  failure there turns the `analyze` check red even with `blocking: false`;
  the job-level `continue-on-error` only keeps the workflow run itself from
  failing.

- Caller trigger: `push`/`pull_request` to `main`, `stg`, `dev` and `schedule`, or only `workflow_dispatch` in repos without GHAS (terracore-page)
- Permissions: `security-events: write`, `actions: read`, `contents: read`
- Check: `analyze`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `language` | string | required | `python`, `javascript-typescript`, ... |
| `queries` | string | `''` | Extra suite (`security-and-quality`). Empty uses the default suite |
| `blocking` | boolean | `false` | `true` fails the check when the analysis or the upload fails |
| `timeout-minutes` | number | `30` | Job time limit |

### `shared-security-audit-node.yml`

Origin: `security.yml` of terracore-front (npm) and the audit job of the
`ci.yml` of okroot-page (npm) and terracore-page (pnpm). Installs
dependencies and runs `npm audit` or `pnpm audit`.

- Caller trigger: whatever the repo uses (`push`/`pull_request`/`schedule`)
- Permissions: `contents: read`
- Secrets: `NPM_PACKAGES_TOKEN` (optional; configures `@lumina-w` GitHub Packages read access before installing and auditing)
- Check: `npm-audit` or `pnpm-audit`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `package-manager` | string | required | `npm` or `pnpm` |
| `node-version` | string | `''` | Node version (`20.x`, `22`) |
| `node-version-file` | string | `''` | Version file (`.nvmrc`) |
| `pnpm-version` | string | `''` | pnpm version. Empty reads `packageManager` from `package.json` |
| `working-directory` | string | `'.'` | Folder with `package.json` and the lockfile |
| `install-command` | string | `''` | Empty uses `npm ci` or `pnpm install --frozen-lockfile` |
| `audit-level` | string | `high` | `low`, `moderate`, `high` or `critical` |
| `blocking` | boolean | `false` | `true` fails the check on findings at or above `audit-level` |
| `timeout-minutes` | number | `15` | Job time limit |

### `shared-security-audit-python.yml`

Origin: `security.yml` of terracore-back. Two jobs: `pip-audit` (dependencies,
blocking by default) and `bandit` (SAST, informational by default).

- Caller trigger: whatever the repo uses (`push`/`pull_request`/`schedule`)
- Permissions: `contents: read`
- Checks: `pip-audit` and `bandit`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `python-version` | string | `''` | Python version (`3.14`, `3.12`) |
| `python-version-file` | string | `''` | Version file (`.python-version`) |
| `working-directory` | string | `'.'` | Folder where pip-audit runs |
| `requirements-file` | string | `requirements.txt` | Requirements audited by pip-audit, relative to `working-directory`; ignored with `uv-lock` |
| `uv-lock` | boolean | `false` | Audits `uv.lock` of `working-directory` instead: `uv export --frozen --all-groups` writes the pinned, hashed list and `pip-audit --no-deps --disable-pip` checks it without resolving again. For repos on `uv`, which have no requirements file |
| `uv-version` | string | `0.13.13` | uv version used for the export |
| `pip-audit-version` | string | `2.9.0` | pip-audit version |
| `pip-audit-blocking` | boolean | `true` | `false` makes pip-audit informational |
| `pip-audit-ignore-vulns` | string | `''` | Space-separated advisory ids pip-audit ignores, each one reported as a warning. Only for an exception the owner accepted while no fixed version exists |
| `bandit-version` | string | `1.9.4` | bandit version |
| `bandit-path` | string | `'.'` | Path bandit scans, relative to the repo root |
| `bandit-exclude` | string | `*/tests/*,*/migrations/*,*/.venv/*,*/venv/*` | Paths excluded from bandit |
| `bandit-blocking` | boolean | `false` | `true` fails the check on bandit findings |
| `timeout-minutes` | number | `15` | Time limit of each job |

### `shared-ci-django.yml`

Origin: the `lint-and-test` and `docker-build` jobs of `ci.yml`
(terracore-back). Two jobs: `lint-and-test` (ruff, black, Django checks,
pytest, against a throwaway PostgreSQL) and `docker-build` (`docker compose
build`, no push).

`lint-and-test` replaces the `services: postgres` container with
`./.github/actions/start-postgres`: service containers need a Docker daemon,
which the organization's ephemeral self-hosted runners do not have, so this
job can run on `runner-label` as well as on `ubuntu-latest`, with the same
database version and throwaway credentials as before. `docker-build` always
runs on `ubuntu-latest`: `docker compose build` itself needs a Docker
daemon, so it is never parameterized to `runner-label`.

ruff and black run from the repo root, where `pyproject.toml` lives, not
from `working-directory`. A linter the requirements file already installs
is used as is; only a missing one is installed, ruff at `ruff-version` and
black at `black-version` (unpinned when empty).

`docker-build` builds the compose services with `docker buildx bake` and a
BuildKit layer cache per service (scope `compose-<service>`).

**Tests inside the image** ([container dependencies standard](https://github.com/lumina-w/engineering-standards/blob/main/docs/engineering-standard/container-dependencies-standard.md)):
set `test-image-target` to the Dockerfile stage that holds the dependencies
and the test tooling (`dev`). Then `test-in-image` replaces `lint-and-test`:
it builds that stage once with the layer cache, mounts the checkout at
`/workspace` and runs `test-commands` inside it with `test-env`, against a
PostgreSQL service container (`postgres-image`). Nothing is installed on the
runner. It needs a Docker daemon, so it runs on `ubuntu-latest`.

**Build arguments**: a Dockerfile that takes the Python version as
`ARG PYTHON_VERSION` (the container dependencies standard keeps the version
only in `.python-version`) needs `python-version-file: .python-version`.
`test-in-image` and `docker-build` read that file and pass its content as
`PYTHON_VERSION`, with any `build-args` lines, to the image build and to every
compose service; the value is also exported, so a compose file that
interpolates `${PYTHON_VERSION:?...}` resolves.

- Caller trigger: the repo's CI (`pull_request`)
- Permissions: `contents: read` (every job)
- Checks: `Lint & test (pytest)` or, with `test-image-target`, `Lint & test (in image)`; `Docker build (backend)` and `gate` (green only when the jobs that ran are, so branch protection can require one name regardless of stack). Require `gate`, not the test job's name, when adopting `test-image-target`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner for `lint-and-test`. `docker-build` always runs on `ubuntu-latest` |
| `python-version` | string | `'3.14'` | Python version |
| `requirements-file` | string | `'backend/requirements/base.txt'` | Requirements file installed and cached, relative to the repo root |
| `working-directory` | string | `'backend'` | Django project directory (`manage.py`, `requirements/`), relative to the repo root |
| `ruff-version` | string | `'0.16.0'` | ruff version |
| `black-version` | string | `''` | Empty installs the latest black, unpinned (today's terracore-back behavior) |
| `compose-file` | string | `'docker-compose.prod.yml'` | Compose file built by `docker-build`, relative to `working-directory` |
| `compose-services` | string | `'web nginx'` | Space-separated compose services built by `docker-build` |
| `test-image-target` | string | `''` | Dockerfile stage with dependencies and test tooling. Set: checks run inside it (`test-in-image`) instead of on the runner |
| `dockerfile` | string | `''` | Dockerfile for `test-image-target`, from the root. Empty uses `<working-directory>/Dockerfile` |
| `postgres-image` | string | `'postgres:17-alpine'` | PostgreSQL service image for `test-in-image` |
| `test-env` | string | the `lint-and-test` env | `KEY=value` lines passed to the test container |
| `test-commands` | string | ruff, black, `check`, `makemigrations --check`, pytest | Bash run in the test container from `/workspace`; `WORKING_DIR` holds `working-directory` |
| `python-version-file` | string | `''` | File with the Python version (`.python-version`), from the root. Set: `test-in-image` and `docker-build` pass it as the `PYTHON_VERSION` build argument |
| `build-args` | string | `''` | Non-secret build arguments for `test-in-image` and `docker-build`, `KEY=value` per line |
| `timeout-minutes-test` | number | `20` | Time limit of `lint-and-test` |
| `timeout-minutes-docker` | number | `15` | Time limit of `docker-build` |

### `shared-no-parent-paths.yml`

Enforces the [Path Standard](/docs/engineering-standard/path-standard.md) on
every tracked file of the caller. It fails on a parent-relative path in any
text file (lockfiles and `CHANGELOG.md` excepted), on a relative import
specifier in JavaScript, TypeScript, Astro, Vue, Svelte, MDX, CSS, SCSS and
Less files, and on a relative Python import. A line that needs one carries
`allow-parent-path` in a comment. Inputs: `exclude` (extended regular
expression of extra paths to skip, `''`), `runner-label` (`''`). Caller job:

```yaml
  paths:
    uses: lumina-w/engineering-standards/.github/workflows/shared-no-parent-paths.yml@vX.Y.Z
```

### `shared-docs-check.yml`

Runs the checks of the
[Documentation Standard](/docs/engineering-standard/documentation-standard.md#enforcement)
on every tracked Markdown file of the caller (`CHANGELOG.md` exempt).

| Job | Checks | Embeds |
|---|---|---|
| `toc` | Generated table of contents, always enforced | `scripts/docs_toc.py` |
| `content` | Links and anchors, external URLs, `.env.example`, documented commands, required files and README data of the repository's kind, paragraph length | `scripts/docs_check.py` |

| Input | Type | Default | Use |
|---|---|---|---|
| `enforce` | boolean | `false` | Fail on the `content` findings; off, they are warnings |
| `exclude` | string | `''` | Regular expression of Markdown paths to skip |
| `link-ignore` | string | `''` | Regular expression of link targets to skip |
| `check-repository` | boolean | `true` | Check required files and README data against `rules/repo-metadata.json`, read at the workflow's own commit |
| `runner-label` | string | `''` | Runner |

Fix locally with `python3 <engineering-standards>/scripts/docs_toc.py --fix`
and `python3 <engineering-standards>/scripts/docs_check.py --enforce`.
Caller job:

```yaml
  docs:
    uses: lumina-w/engineering-standards/.github/workflows/shared-docs-check.yml@vX.Y.Z
    with:
      enforce: true
```

### `shared-gitleaks.yml`

Origin: the `gitleaks` job of the `ci.yml` of terracore-back and
terracore-front. Scans the PR diff or the pushed commits for secrets.

- Caller trigger: the repo's CI (`pull_request`)
- Permissions: `contents: read`, `pull-requests: read`
- Secrets: `GITLEAKS_LICENSE`. The action requires it for organization repos; it has to exist in the Dependabot secret store too
- Check: `Secret scan (gitleaks)`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `timeout-minutes` | number | `10` | Job time limit |

### `shared-cd-docker-publish.yml`

Origin: the `docker-publish` job of `cd-staging.yml`/`cd-production.yml`
(terracore-front, okroot-back) and `docker-build-push.yml` (okroot-front).
Builds the image, scans it with Trivy (always; fails on any fixable
CRITICAL or HIGH), pushes it to GHCR with the tag `<tag-prefix>-<full sha>`
and, if asked, sends a `repository_dispatch`. The pushed image is the one
that was scanned. An accepted finding goes in the repository's `.trivyignore`
with its reason in a comment and an expiry (`CVE-2026-1234 exp:2027-03-01`);
the job fails on an entry without `exp:`, and Trivy stops honoring an entry
once it expires. The dispatch only fires on a real `push`, never on
`workflow_dispatch`. Both builds use Buildx and the BuildKit layer cache in
the GitHub Actions cache (scope `cd-<target>`, `cd-image` without a target),
so an unchanged lockfile never reinstalls dependencies.

- Caller trigger: `push` to `stg` or `main` (and `workflow_dispatch` to republish without notifying)
- Permissions (granted by the caller): `contents: read` and `packages: write`; `contents: write` when dispatching to the same repo without `DISPATCH_TOKEN`
- Secrets: `BUILD_ARGS` (optional, `KEY=value` per line), `DISPATCH_TOKEN` (optional; required when `dispatch-target-repo` is another repo) and `NPM_PACKAGES_TOKEN` (optional; passed as BuildKit secret `npm_token` to `docker/build-push-action`). Without `DISPATCH_TOKEN` it uses the workflow token
- Dispatch payload: `{"environment": <tag-prefix>, "image_digest": ..., "image": ..., "sha": ...}`, which covers the fields terracore-back, okroot-back and okroot-front read today
- Outputs: `image` (name:tag) and `digest`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `dockerfile` | string | `''` | Dockerfile path from the root. Empty uses `<context>/Dockerfile` |
| `context` | string | `'.'` | Build context |
| `image-name` | string | `''` | Full GHCR image name. Empty uses `ghcr.io/<owner>/<repo>` |
| `tag-prefix` | string | required | Tag prefix (`stg`, `main`, `prod`); also sent as `environment` in the payload |
| `build-args` | string | `''` | Non-secret build args, `KEY=value` per line |
| `environment` | string | `''` | GitHub Environment of the job. Empty binds none |
| `trivy-scan` | boolean | `true` | Deprecated and ignored: the scan always runs. `false` only logs a warning |
| `target` | string | `''` | Dockerfile stage to build (`runtime` under the container dependencies standard). Empty builds the last stage |
| `cache` | boolean | `true` | Reuses and saves the BuildKit layer cache |
| `dispatch-event` | string | `''` | `repository_dispatch` event type. Empty sends nothing |
| `dispatch-target-repo` | string | `''` | `owner/repo` that receives the dispatch. Empty uses the current repo |
| `timeout-minutes` | number | `15` | Job time limit |

Environment secrets: the caller job cannot have `environment`, so it cannot
pass them. If the `environment` input is used and that Environment has
secrets named `BUILD_ARGS` or `DISPATCH_TOKEN`, those replace the ones the
caller passes.

```yaml
jobs:
  publish:
    uses: lumina-w/engineering-standards/.github/workflows/shared-cd-docker-publish.yml@v0.12.0
    permissions:
      # write: dispatch to the same repo with the workflow token
      contents: write
      packages: write
    with:
      tag-prefix: stg
      dockerfile: Dockerfile.prod
      dispatch-event: backend-image-updated
    secrets:
      BUILD_ARGS: |
        API_URL=${{ secrets.API_URL }}
```

### `shared-ci-astro.yml`

Origin: the `quality`, `build` and `e2e` jobs of terracore-page's `ci.yml`.
Three jobs for an Astro/pnpm repo: `quality` (Prettier, ESLint, `astro check`,
Vitest with coverage), `build` (needs `quality`, warns instead of failing when
`dist/` exceeds `dist-size-warning-mb`) and `e2e` (needs `quality`, installs
only the Chromium browser, no `--with-deps`, since the runner image already
ships Chrome's system libraries and a job cannot `apt-get`; the browser is
cached by Playwright version and downloaded only when the lockfile moves it). `ci.yml`'s two
other jobs are not part of this workflow: secret scanning is unified on
`shared-gitleaks.yml`, and the dependency audit already has its own
`shared-security-audit-node.yml`.

The `gate` job also uses the caller's `runner-label` (in every shared CI
workflow), so consumers on the organization's self-hosted runner do not need
GitHub-hosted runner capacity for this final check.

- Caller trigger: `pull_request` to `main`, `stg`, `dev`
- Permissions: `contents: read` per job
- Secrets: `NPM_PACKAGES_TOKEN` (optional; configures `@lumina-w` GitHub Packages read access before `pnpm install`)
- Checks: `Format & Lint`, `Build`, `E2E (Playwright)` and `gate` (green only when all of the above are, so branch protection can require one name regardless of stack)

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `node-version-file` | string | `'.nvmrc'` | Version file passed to `actions/setup-node`; `test-in-image` also passes its content as the `NODE_VERSION` build argument (skipped with a warning when the file does not exist) |
| `build-args` | string | `''` | Non-secret build arguments, `KEY=value` per line, added to `NODE_VERSION` for every image build |
| `dist-size-warning-mb` | number | `50` | `build` logs a `::warning::` (does not fail) when `dist/` exceeds this size, in MB |
| `timeout-minutes-quality` | number | `15` | Time limit of the `quality` job |
| `timeout-minutes-build` | number | `15` | Time limit of the `build` job |
| `timeout-minutes-e2e` | number | `20` | Time limit of the `e2e` job |
| `test-image-target` | string | `''` | Dockerfile stage with the dependencies, the test tooling and the source (`dev`). Set: the host jobs are skipped and `test-in-image` (check `Checks (in image)`) builds that stage with the layer cache and runs `test-commands` inside it |
| `test-commands` | string | format check, lint, typecheck, coverage, build and E2E with `pnpm` | Shell run inside the test image, from its working directory |
| `docker-runner-label` | string | `''` | Runner for `test-in-image`; empty is `ubuntu-latest`, a private repo passes its image runner |
| `context` | string | `'.'` | Docker build context for `test-in-image` |
| `dockerfile` | string | `''` | Dockerfile path from the repo root. Empty uses `<context>/Dockerfile` |

### `shared-lighthouse.yml`

Origin: terracore-page's `lighthouse.yml`. Builds the site and audits it with
Lighthouse CI (`treosh/lighthouse-ci-action`, axe-core under the hood for the
accessibility checks), uploading the report to Lighthouse CI's temporary
public storage.

- Caller trigger: `push` to `main`/`dev` and `pull_request` to `main`/`stg`/`dev`
- Permissions: `contents: read`
- Check: `Lighthouse CI`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `node-version-file` | string | `'.nvmrc'` | Version file passed to `actions/setup-node` |
| `config-path` | string | `'./lighthouserc.json'` | Lighthouse CI config, relative to the repo root |
| `timeout-minutes` | number | `15` | Job time limit |

### `shared-release.yml`

Implements the release standard of dev-standards
([`docs/release-standard.md`](https://github.com/lumina-w/engineering-standards/blob/main/docs/release-standard.md)).
Checks out the release branch, runs every check and only then creates the tag
`v<version>` on the branch head and the GitHub release in one call, with the
changelog section of that version as the notes. If a check fails, nothing is
created. The checks: the version is valid semantic versioning without the `v`,
the `prerelease` input matches the version suffix, the tag and a release for it
do not exist yet, the version file (when set) carries the same version, and the
changelog has a non-empty `## [<version>]` section.

- Caller trigger: `workflow_dispatch` with a `version` input (and optional
  `prerelease` and `dry-run`), on the repo's default branch. The workflow always
  checks out `release-branch`, so the caller does not need to reach `main` first.
- Permissions: `contents: write` on the job only; it uses the workflow token.
- Check: `Tag and release`
- Outputs: `tag` and `url` of the created release (empty on a dry run).
- It does not start other workflows: a release created with the workflow token
  triggers none.

| Input | Type | Default | Use |
|---|---|---|---|
| `version` | string | required | Version without the `v`, e.g. `1.4.2` or `1.5.0-rc.1` |
| `prerelease` | boolean | `false` | Must be true when the version has a suffix, and only then |
| `dry-run` | boolean | `false` | Runs every check and reports what would be created, without creating anything |
| `changelog-path` | string | `'CHANGELOG.md'` | Changelog, relative to the repo root |
| `version-file` | string | `'package.json'` | JSON file whose `version` must equal the version. Empty skips the check |
| `release-branch` | string | `'main'` | Branch the tag is created on and the checks run on |
| `runner-label` | string | `''` | Runner label |

Minimal caller (`.github/workflows/release.yml`):

```yaml
name: Release
on:
  workflow_dispatch:
    inputs:
      version:
        description: 'Version without the v, e.g. 1.4.2'
        required: true
        type: string
      prerelease:
        type: boolean
        default: false
      dry-run:
        type: boolean
        default: false
permissions: {}
jobs:
  release:
    uses: lumina-w/engineering-standards/.github/workflows/shared-release.yml@v0.12.0
    permissions:
      contents: write
    with:
      version: ${{ inputs.version }}
      prerelease: ${{ inputs.prerelease }}
      dry-run: ${{ inputs.dry-run }}
      changelog-path: docs/CHANGELOG.md
      runner-label: '["self-hosted", "build", "lumina-w"]'
```

### `shared-ci-design-system.yml`

Reusable CI gate for `@lumina-w/*-ui` packages following the React
Design System Standard: `quality` (`pnpm install --frozen-lockfile`, Prettier,
ESLint, TypeScript, Vitest unit + SSR coverage, Vite library build, Storybook
static build and `pnpm pack --dry-run`), `a11y` (Playwright + `axe-core` WCAG
2.2 AA checks in light and dark themes against the built Storybook) and `gate`.

- Caller trigger: `pull_request` to `main` and `push` to non-`main` branches
- Permissions: `contents: read` per job
- Secrets: `NPM_PACKAGES_TOKEN` (optional)
- Checks: `Lint, types, coverage & build`, `Accessibility (WCAG 2.2 AA)` and `gate`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label |
| `node-version-file` | string | `'.nvmrc'` | Version file passed to `actions/setup-node`; `test-in-image` also passes its content as the `NODE_VERSION` build argument (skipped with a warning when the file does not exist) |
| `build-args` | string | `''` | Non-secret build arguments, `KEY=value` per line, added to `NODE_VERSION` for every image build |
| `timeout-minutes-quality` | number | `20` | Time limit of `quality` |
| `timeout-minutes-a11y` | number | `20` | Time limit of `a11y` |
| `test-image-target` | string | `''` | Dockerfile stage with the dependencies, the test tooling and the source (`dev`). Set: the host jobs are skipped and `test-in-image` (check `Checks (in image)`) builds that stage with the layer cache and runs `test-commands` inside it |
| `test-commands` | string | the `quality` and `a11y` steps with `pnpm` | Shell run inside the test image, from its working directory |
| `docker-runner-label` | string | `''` | Runner for `test-in-image`; empty is `ubuntu-latest`, a private repo passes its image runner |
| `context` | string | `'.'` | Docker build context for `test-in-image` |
| `dockerfile` | string | `''` | Dockerfile path from the repo root. Empty uses `<context>/Dockerfile` |

### `shared-release-design-system.yml`

Runs `semantic-release` for the `@lumina-w/*-ui` libraries, which are
main-only repositories, as the [React design system
standard](engineering-standard/react-design-system-standard.md) requires:

- It refuses any ref other than `refs/heads/main` unless `dry-run: true`.
- Every push to `main` with a versionable change publishes `X.Y.Z` on
  `latest` of the public npm registry and creates the Git tag and GitHub
  release, without pushing commits back. The repository's semantic-release
  config is `"branches": ["main"]` (the template's `.releaserc.json`).
- Nothing is installed on the runner: it builds the `build-target` stage,
  copies `package-dir` and `storybook-dir` out of it (the Storybook zipped as
  `<storybook-dir>.zip` for the `@semantic-release/github` assets), and runs
  `pnpm exec semantic-release` inside the `dev-target` stage with the
  checkout's `.git` and that output mounted.
- npm trusted publishing (OIDC) authenticates the publication: no npm token
  exists, and the package registers the caller's repository and workflow as
  its trusted publisher on npmjs.com.
- semantic-release pushes the tag and checks it may push to `main`, which
  only the owner and the `lumina-w-release` and `lumina-w-automerge` Apps
  may do, so it runs with a `lumina-w-release` App token (client id in the
  `RELEASE_APP_CLIENT_ID` organization variable). The workflow token is
  refused there, and the run fails when the App is not configured.

- Caller trigger: `push` to `main`, and `workflow_dispatch`
- Permissions: `contents: write`, `issues: write`, `pull-requests: write`, `id-token: write`
- Secrets: `RELEASE_APP_PRIVATE_KEY` (required, passed by name)
- Check: `Publish package & GitHub release`

| Input | Type | Default | Use |
|---|---|---|---|
| `runner-label` | string | `''` | Runner label; it needs a Docker daemon |
| `node-version-file` | string | `'.nvmrc'` | Version file passed to the image builds as `NODE_VERSION` |
| `context` | string | `'.'` | Docker build context |
| `dockerfile` | string | `''` | Dockerfile path from the repo root. Empty uses `<context>/Dockerfile` |
| `dev-target` | string | `'dev'` | Stage with the dependencies, git and the source; semantic-release runs in it |
| `build-target` | string | `'build'` | Stage holding the built package and Storybook under `/app` |
| `package-dir` | string | `'dist'` | Built package directory inside the build stage |
| `storybook-dir` | string | `'storybook-static'` | Static Storybook directory inside the build stage; empty skips the archive |
| `dry-run` | boolean | `false` | Runs `semantic-release --dry-run` without publishing |
| `timeout-minutes` | number | `30` | Job time limit |

## Actions

### `start-postgres`

Composite action for test jobs that used a `services: postgres` container,
which needs a Docker daemon the organization's ephemeral runners do not have.
It runs `initdb` and `pg_ctl` from `/usr/lib/postgresql/<version>/bin`, with
the cluster in `$RUNNER_TEMP`, listening on `localhost:<port>` with password
authentication, and creates the database. The lumina-w runner image ships
PostgreSQL 16. `ubuntu-latest` (Ubuntu 26.04 since November 2026) does not:
when the requested version is missing and the runner has passwordless sudo,
the action installs it with apt, from the distribution or else from
apt.postgresql.org. Without sudo it fails and lists the versions it found.

```yaml
steps:
  - uses: lumina-w/engineering-standards/.github/actions/start-postgres@v0.12.0
    with:
      database: test_db
      user: test_user
      password: test_pass
```

| Input | Required | Default | Use |
|---|---|---|---|
| `database` | yes | | Database to create |
| `user` | yes | | Superuser to create |
| `password` | yes | | Its password. Test-only, never a real secret |
| `port` | | `'5432'` | TCP port on `localhost` |
| `version` | | `'16'` | Major version whose binaries to use |


## Versioning

These workflows ship with the package: a change to one of them is a change
to this repo, versioned from its PR title and tagged after the merge, exactly
as "Releasing" in `CONTRIBUTING.md` describes. A workflow
change that a caller must adapt to (a new required input or secret, a
renamed or removed input, a check name that changes) is a breaking change:
say so in the changelog and open the matching PR in each caller.
