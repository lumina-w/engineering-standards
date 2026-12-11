# Monorepo Standard

- Status: **pilot**. Approved by the owner on 2026-12-11 for okroot, Mi Kairo,
  TerraCore and Lúmina W. okroot migrates first, end to end to production;
  this standard becomes final once the owner reviews okroot's results, and
  the other products change no code before that.
- Scope: a product whose components (API, web app, UI library, landing page,
  documentation site) live in one repository.

A monorepo keeps one repository per product and one folder per component.
Each component keeps its own version, changelog and release, as the
[Versioning Standard](versioning-standard.md) and the
[release standard](/docs/release-standard.md) define; the branch flow, the
commit rules and the deploy targets do not change. The commands every
monorepo offers are in the [Monorepo Commands](monorepo-commands.md)
standard, and the files to copy are in
[`templates/monorepo/`](/templates/monorepo/README.md).

## Contents

<!-- toc -->
- [Repository](#repository)
- [Layout](#layout)
- [Branches, commits and releases](#branches-commits-and-releases)
- [The UI library](#the-ui-library)
- [Toolchain](#toolchain)
- [Containers](#containers)
- [CI](#ci)
- [CD](#cd)
- [Secrets](#secrets)
- [Vercel](#vercel)
- [Migrating a product](#migrating-a-product)
  - [Preconditions](#preconditions)
  - [Sequence](#sequence)
  - [Importing a repository](#importing-a-repository)
  - [Retiring the imported repositories](#retiring-the-imported-repositories)
  - [Rollback](#rollback)
- [What to expect from a monorepo](#what-to-expect-from-a-monorepo)
<!-- tocstop -->

## Repository

- The monorepo is the product's existing backend repository, restructured and
  renamed to the product slug: `okroot-back` becomes `okroot`,
  `mikairo-back` becomes `mikairo`, `terracore-back` becomes `terracore`,
  `luminaw-os-back` becomes `luminaw`. The rename keeps issues, pull
  requests, secrets, environments, rulesets, the self-hosted runner
  registration and GitHub's redirect from the old name.
- The old name is never reused: a new repository with that name breaks the
  redirect.
- The other repositories of the product are imported into it, then retired
  (see [Retiring the imported repositories](#retiring-the-imported-repositories)).

## Layout

| Folder | Component | Deploys to |
|---|---|---|
| `api/` | Backend (Django, Python with `uv`) | VPS |
| `web/` | Web application (Vite and React) | VPS |
| `ui/` | UI library `@<product>/ui` | Nowhere; consumed inside the repository |
| `page/` | Landing page (Astro) | Vercel |
| `docs/` | Public documentation site | Vercel |
| `blog/` | Blog (Lúmina W only) | Vercel |
| `deploy/` | VPS compose files, edge, deploy, rollback, backup and cron scripts with their tests | Not a component |

- The component name is the folder name everywhere: tags, changelog path,
  `docs/versions.json` key, image name suffix, `--filter`, labels.
- At the root: `.github/`, `CLAUDE.md`, `AGENTS.md` (each folder adds a short
  `CLAUDE.md` of its own), `.commitlintrc.json`, `renovate.json`,
  `CODEOWNERS` (one owner rule per folder), `package.json`,
  `pnpm-workspace.yaml`, `pnpm-lock.yaml`, `turbo.json`, `.nvmrc`,
  `lefthook.yml` and the local `compose.yml`.
- `docs/` is the public site only. Internal documentation that changes with
  the code stays in the product's repository, next to the code it
  describes: the API contract notes and the repository roadmap in
  `api/docs/`, the deploy runbook in `deploy/`. Agents and reviewers read it
  in the same checkout, and it changes in the same pull request as the code.
- Business and historical material (product decisions, audits, commercial
  documentation) lives with Lúmina OS's internal documentation, never in a
  product repository.
- The API contract is `api/openapi.yaml`, owned by the backend; its
  `info.version` is the `api` version. The documentation site renders it when
  it is public and the web app generates its types from it. There is no copy.
  Contracts vendored from other products stay in `api/contract/`.

## Branches, commits and releases

- One `dev -> stg -> main` flow for the whole repository, exactly as the
  [Git flow](/docs/claude-git-flow.md) describes: automerge into `dev`,
  `promote-dev-to-stg`, `validate-pr-base`, merge commits only, the owner
  merges `stg` and `main` by hand. A component that was main-only before (a
  UI library) joins this flow and gets pre-releases on `stg`.
- There are no hotfix branches. An urgent fix takes the fast path
  `dev -> stg -> main`; unfinished work of another component that would ride
  along is turned off with a feature flag or reverted in `dev` first.
- Commits and PR titles follow Conventional Commits with the existing scopes.
  The component of a change is the folder it touches, not its scope. A PR
  that touches two folders versions both; keep PRs to one component when
  possible.
- Releases stay automatic and independent per component: `shared-release-flow.yml`
  with its `components` input (see the [release standard](/docs/release-standard.md#monorepo)).
  Tags are `<component>-vX.Y.Z` and `<component>-vX.Y.Z-rc.N`. The backend's
  `v*` tags from before the migration stay; the first `api-vX.Y.Z` is created
  on the same commit as the last `v*` release.
- Database changes follow expand and contract: one promotion ships `api` and
  `web` together, and a rollback is per component.

## The UI library

- `ui/` holds the product's components and design tokens as the package
  `@<product>/ui` (`@okroot/ui`, `@mikairo/ui`, `@terracore/ui`,
  `@luminaw/ui`). It is never published to a registry.
- Consumers declare `"@<product>/ui": "workspace:^X.Y.Z"`. pnpm refuses to
  install when the library's version no longer satisfies the range, so a
  major release of `ui` forces each consumer to raise its range on purpose,
  in the same PR.
- It is still versioned: `ui-vX.Y.Z` tags, `ui/CHANGELOG.md`, the
  `version` of `ui/package.json`, and a Storybook built for each release.
- A change under `ui/` runs the CI of every consumer (`web`, `page`, `blog`).
- A consumer outside the product (Lúmina W's library for `wavival-os` and
  `wavival.dev`) installs the tarball attached to each `ui-vX.Y.Z` release
  (`pnpm pack`), never a branch or a commit.

## Toolchain

- One pnpm workspace at the root with a single lockfile. Node 24 and pnpm 11,
  pinned in `.nvmrc`, `packageManager`, CI and every Dockerfile.
- pnpm keeps its isolated `node-linker`; `shamefully-hoist` is never set, so
  folders can hold different majors of the same package (Tailwind, Astro).
- Turborepo runs the tasks. `api/package.json` is a private wrapper without
  dependencies whose scripts call `uv run`, so one command covers Python and
  JavaScript.
- Configuration at the root is minimal; each folder keeps its own ESLint,
  Prettier, TypeScript and Ruff configuration.

## Containers

- Each image has its Dockerfile in its folder (`api/Dockerfile`,
  `web/Dockerfile`) and builds with the repository root as context, because
  `web` needs `ui/` and the root lockfile.
- Each Dockerfile has its own ignore file next to it
  (`api/Dockerfile.dockerignore`, `web/Dockerfile.dockerignore`, which
  BuildKit reads), so an image never copies the other folders.
- Images are `ghcr.io/lumina-w/<product>-api` and
  `ghcr.io/lumina-w/<product>-web`, tagged with the commit and the component
  version (`api-v1.4.0-rc.1`, then `api-v1.4.0` on the same digest) and
  deployed by digest. The images under the old names stay until the rollback
  window closes.
- The root `compose.yml` runs the local environment with the ports of
  [`rules/environments.json`](/rules/environments.json).

## CI

- One `ci.yml`. A first job detects which folders changed; a job per
  component runs only when its folder changed (and every consumer when `ui/`
  changed; everything when a root file changed).
- A `gate` job with `if: always()` needs every other job and fails when one
  failed or was cancelled; skipped jobs pass. `gate` is the only required
  check of every branch, so a path filter never leaves a PR waiting on a
  check that did not run.
- Security runs once for the repository: gitleaks, CodeQL for Python and
  JavaScript, the dependency audits and Trivy per image.
- Docker layer caching in GHCR from the first day. A remote Turborepo cache
  is decided after measuring the pilot.

## CD

- One `cd.yml` on push to `stg` and `main`: it builds, scans and pushes only
  the images whose folders changed, then deploys the new digests to the VPS
  in one job on the product's self-hosted runner. A component that did not
  change keeps its running digest.
- The cross-repository `repository_dispatch` between frontend and backend
  disappears; so does its token.
- Each component declares the environments it deploys to (for example the
  Lúmina W web app deploys only from `main`).
- Concurrency groups are per component and environment.

## Secrets

- Secrets and variables live in the `staging` and `production` GitHub
  environments, with protection rules; the `_STG` and `_PROD` repository
  variables go away.
- The self-hosted runner only runs deploy jobs.
- Two imported repositories that used the same secret name with different
  values get one name per component.

## Vercel

- `page`, `docs` and `blog` keep their Vercel projects, linked to the
  monorepo with the folder as Root Directory. The Ignored Build Step is
  `npx turbo-ignore`, so a commit that does not touch the folder or `ui/`
  does not build.
- A project is relinked when the migration pull request reaches `main`. Its
  settings (production branch, domains, environment variables) are recorded
  before and checked after.

## Migrating a product

### Preconditions

- The standard and the shared workflows of this release are adopted.
- Every repository to import has `dev == stg == main` and no open pull
  request; otherwise work that was never released reaches `main` with the
  next promotion. Reaching that state is a release to production by the
  owner, verified in production, not a formality.
- The backend repository too, before its restructure: the restructure never
  rides with another pending promotion, so a rollback can separate them.
- Local worktrees, branches and stashes of the repositories to import are
  merged or dropped.
- Inventory: secrets and their name collisions, rulesets and reviewers,
  GitHub App access (Claude, Renovate, Vercel, CodeQL), OIDC trust policies
  that name `repo:lumina-w/<repo>`, GHCR packages, Vercel settings, runners,
  the VPS image variables and deploy wrappers, and every reference to the
  repository names (agents callers, this repository's lists, Lúmina OS,
  footers, `repository` fields, badges, the organization profile).

### Sequence

The whole migration of a product travels as one pull request per
repository, opened when that repository's work is done; each step below is a
commit pushed to that branch. The pull requests then follow
`dev -> stg -> main`; nothing is pushed straight to a protected branch and
nothing is force-pushed.

1. **Prepare the backend.** Internal documentation leaves `docs/` (to
   `api/docs/`, `deploy/` or Lúmina OS, as described above); the
   toolchain is aligned (Node, pnpm, `uv`, a `[project] version` in
   `pyproject.toml`).
2. **Restructure the backend:** `git mv` of the Django project to `api/`
   first, then of the deploy files to `deploy/`, with the new CI, CD and
   deploy paths in the same commits. Rulesets do not travel in a pull
   request: the owner switches the required check to `gate` right before the
   migration pull request merges. When it reaches each environment: pull on the VPS where there is a checkout,
   reinstall the cron with `deploy/install-cron.sh`, run
   `deploy/deploy.sh --dry-run`, and check the next nightly backup.
3. **Rename the repository** once the migration is stable on `main`, after
   updating OIDC trust. Then every reference is updated once, in one pull request per
   repository, covering both the moved documentation and the new name.
4. **Workspace root:** `package.json`, `pnpm-workspace.yaml`, `turbo.json`,
   `lefthook.yml`, `compose.yml` and the commands.
5. **Import `web`** with the unified CD and the image and VPS variable
   switch. The old frontend keeps deploying until the unified CD reaches
   `main`.
6. **Create or import `ui/`.**
7. **Import `page`, `docs` and `blog`**, one at a time; Vercel is relinked
   when the migration pull request reaches `main`.
8. **Retire** the imported repositories.

Each product has a date, an owner and a definition of done: production
served from the monorepo, one automatic release of each component, the
window closed and the imported repositories deleted.

### Importing a repository

- The backend keeps its full history. An imported repository brings only the
  last month of its `main`: the first commit after the cutoff becomes a root
  with `git replace --graft`, `git filter-repo --to-subdirectory-filter
  <folder>` makes it permanent, and the result is merged into a branch from
  `dev` with `--allow-unrelated-histories` on the migration branch.
- Tags older than the cutoff are dropped. A baseline tag
  `<component>-vX.Y.Z` with the version in production goes on the imported
  root, so the release workflow computes the next version from it. The notes
  of the dropped releases are copied as text into `<folder>/CHANGELOG.md`.
- `git filter-repo --analyze` runs first, to catch large binaries.
- Each import regenerates `.gitleaksignore`: its fingerprints
  hold commit hashes and paths, and both change.
- Links to the old repository (edit links, footers, `repository` fields) are
  replaced in the same commits.
- A repository is frozen from its import until the migration pull request
  reaches `main`; the others keep working.

### Retiring the imported repositories

- Read-only (archived) for two weeks after the production cutover: the
  rollback window.
- When the window closes: open issues move with `gh issue transfer`, an
  encrypted `git bundle` of each repository goes to R2, and the owner deletes
  the repositories and their GitHub Packages and GHCR packages. A package on
  the public npm registry is only deprecated, because npm does not unpublish
  a package with downloads.
- Local clones of the old repositories are deleted once their work has
  landed; the product has one clone with its worktrees in
  `.agents/worktrees/`.

### Rollback

- A failed migration is reverted as a whole: the revert of its merge commit
  in `dev` is promoted like any change.
- During the window the imported repositories can deploy again: they are
  unarchived, their images and names are still in GHCR, Vercel is linked back
  and the runner returns. Changes made in the monorepo meanwhile are carried
  back by hand.
- The procedure is written in the product's roadmap before its cutover.

## What to expect from a monorepo

| Area | What can happen | What the standard does |
|---|---|---|
| History | `git blame` and `bisect` reach further in `api/` than in imported folders; CodeQL and Dependabot alerts reopen on moved paths; links to old pull requests die with the repositories | Encrypted bundle in R2; one triage of the reopened alerts; old notes in the changelogs |
| History | `.gitleaksignore` fingerprints stop matching | Regenerated with each import |
| Promotion | One promotion moves every component, so a broken component holds back a fix in another | Fast path, feature flags, revert in `dev` |
| Deploy | `api` and `web` ship together but roll back separately | Expand and contract migrations |
| GitHub | The rename breaks references by name; the OIDC `sub` claim changes; old required checks block pull requests; Apps lose access | Inventory before migrating; `gate` as the only required check |
| Security | Every secret of the product sits in one public repository with a self-hosted runner | Environments with protection; the runner only deploys |
| CI | Skipped jobs leave checks pending; pull requests over several components are slow | `gate`; one component per pull request; layer cache |
| VPS | Moving `deploy.sh` or `ops/` breaks the deploy or the backup cron silently | Same pull request as the CI change, VPS checklist, check of the next backup |
| Docker | A root context copies the whole repository | One ignore file per Dockerfile; Trivy |
| Vercel | Every push triggers builds; relinking loses settings | `turbo-ignore`; settings recorded and checked |
| JavaScript workspace | Hoisting conflicts; root configuration applied where it does not belong; one lockfile for everything | Isolated linker; minimal root configuration; Renovate grouped per component |
| Releases | Release pull requests racing on `docs/versions.json`; `v*` and `api-v*` tags side by side | One release pull request per run; explicit tag prefixes |
| Ownership | Everything in one place | `component:<name>` labels, `CODEOWNERS` per folder, issue templates with a component field |
| Local and agents | Orphan clones and worktrees; hooks and the Dev and QA agents assume one repository per component | One clone per product; agents read `docs_path`; hooks and Lúmina OS updated |
| Process | Freezing several repositories holds back delivery | Imports are the last commits of the branch, so each repository is frozen only from its import to the merge |
