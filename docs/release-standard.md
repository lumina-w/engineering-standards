# Release standard

How the Lúmina W product repos version and release. This is the canonical text:
a reusable release workflow in this repo's `.github/workflows/` (moved here
from `lumina-w/agents` on 2026-12-05) implements it, and each product repo calls that workflow from a short
`release.yml` (see [Adoption](#adoption)).

Last updated: 2026-12-05. Releases are automatic: nobody picks a version or runs
a workflow by hand.

## Contents

<!-- toc -->
- [Scope](#scope)
- [Tag and release](#tag-and-release)
- [Version format](#version-format)
- [Choosing the next version](#choosing-the-next-version)
- [Automatic release](#automatic-release)
  - [First release](#first-release)
  - [Main-only repositories](#main-only-repositories)
  - [Hotfix](#hotfix)
  - [Rollback](#rollback)
  - [Monorepo](#monorepo)
- [Changelog](#changelog)
- [Version file](#version-file)
- [What the workflow enforces](#what-the-workflow-enforces)
- [Permissions and security](#permissions-and-security)
- [Adoption](#adoption)
<!-- tocstop -->

## Scope

- **Applies to** every product repository listed in
  [`rules/environments.json`](/rules/environments.json). The
  [Versioning Standard](engineering-standard/versioning-standard.md) defines
  what else is versioned (images, APIs, libraries, schema, configuration).
- **Main-only repositories** (`lumina-w/agents` and
  `lumina-w/engineering-standards`) release automatically too, from their
  single branch: see [Main-only repositories](#main-only-repositories).

## Tag and release

- **Tag:** a git tag `vX.Y.Z` that points at one commit. It fixes the version.
- **Release:** a GitHub page built on a tag, with the release notes. A release
  always points at a tag; a tag can exist without a release.
- In the product repos every version has both: the workflow creates the tag and
  the release in one call.

## Version format

- `vMAJOR.MINOR.PATCH` (semantic versioning), for example `v1.4.2`.
- A pre-release adds a suffix: `v1.5.0-rc.1`. It is published with the GitHub
  pre-release flag and never as "latest".

## Choosing the next version

The increment comes from the Conventional Commit type of every change that
reached `main` since the previous tag. Each PR lands on `dev` with a merge commit that carries its title, so the
PR titles are the source.

| Change | Increment | Example |
|---|---|---|
| `fix`, `perf` | PATCH | `fix(auth): ...` |
| `feat` | MINOR | `feat(ui): ...` |
| Breaking change: a `!` after the type, or `BREAKING CHANGE:` in the PR body | MAJOR | Removing an API route or changing its response |
| `docs`, `style`, `refactor`, `test`, `build`, `ci`, `chore`, `revert` | none on their own | Ride with the next version |

- The highest level among the changes wins.
- A change that breaks compatibility is, for example: a migration that drops data
  or changes the meaning of a column, removing or renaming a public route or
  environment variable, or changing public URLs.
- A product reaches `1.0.0` when it reaches production: see
  [First release](#first-release).
- Read the PR titles merged into `dev`, not the history of `main`: promotions
  land on `main` as `chore(deploy): promote ...` commits, which hide the types
  of what they carry.

## Automatic release

Versioning and releases happen on their own, from the changes that reach each
branch. Nobody chooses a version, edits a changelog by hand or runs a release
workflow.

| Event | What the release workflow does |
|---|---|
| A PR merges into `dev` | Nothing. Its title is the record of the change |
| A promotion reaches `stg` | Computes the next version and publishes a pre-release `vX.Y.Z-rc.N` |
| A promotion reaches `main` | Publishes `vX.Y.Z`, the version of the last pre-release, and syncs the changelog |

1. **Computing the version.** On every push to `stg` or `main`, the workflow
   lists the PRs merged into `dev` whose merge commit the pushed commit
   contains and the previous `vX.Y.Z` tag does not. It applies the table in
   [Choosing the next version](#choosing-the-next-version) to their titles: the
   highest level wins. If none of them changes the version (only `docs`,
   `chore`, `ci` and similar), no version is created.
2. **Pre-release on `stg`.** The first promotion of a version to `stg` creates
   `vX.Y.Z-rc.1`; each later promotion before `main` creates the next `rc.N`,
   and raises `X.Y.Z` if a newer change needs a higher level. The pre-release
   is published with the GitHub pre-release flag and never as "latest".
3. **Release on `main`.** The promotion to `main` creates `vX.Y.Z` on that
   commit, with the version of the last pre-release on `stg`. What reaches
   production is exactly what staging ran.
4. **Release notes and changelog.** The workflow writes the notes from the PR
   titles, grouped as Breaking, Added (`feat`), Fixed (`fix`, `perf`) and
   Other, each with its PR link. It then opens a PR into `dev`,
   `chore(release): vX.Y.Z`, that adds that section to the changelog and sets
   the version file, with auto-merge. Nobody edits either by hand.
5. **Images.** The image built for the `stg` commit is tagged
   `vX.Y.Z-rc.N`; the release on `main` adds the `vX.Y.Z` tag to the same
   digest instead of building a new one.

- **Pages and documentation sites** have no `stg` environment but
  do have the `stg` branch. A promotion to `stg` still creates the
  `vX.Y.Z-rc.N` pre-release; it is simply not deployed anywhere.
- **A promotion with no versionable change** (only `docs`, `chore`, `ci` and
  similar) creates no version and is still deployed. Its image carries only
  the commit SHA, and the health endpoint and `/version.json` report the
  previous version with the new commit.

Exceptions to automation:

- **Libraries** (the UI libraries) are main-only repositories and release
  with semantic-release, which applies the same table to the same
  Conventional Commit titles: every merge into `main` with a versionable
  change publishes `X.Y.Z` on `latest` of the public npm registry. They have
  no `dev` or `stg` and no pre-releases. The
  [React Design System Standard](engineering-standard/react-design-system-standard.md)
  covers their publication.

### First release

Being in production is version 1. The first release a repository publishes
on `main` is `v1.0.0`, and the pre-releases on `stg` before it are
`v1.0.0-rc.N`, whatever changes they carry. A repository already in
production on a `0.x` version moves to `v1.0.0` with its next release on
`main`. After that, the table above applies; no repository publishes a new
`0.x` version.

### Main-only repositories

`lumina-w/agents` and `lumina-w/engineering-standards` have no `dev` or
`stg`. There are no pre-releases, and nobody picks a version by hand.

- `lumina-w/agents`: every merge into `main` runs the same computation over
  the PR titles merged since the previous tag and, if a change is versionable,
  creates the tag `vX.Y.Z` and its release, then opens the
  `chore(release): vX.Y.Z` PR with the changelog and the version file, with
  auto-merge. The workflow also moves the major tag (`v4`) that the AI agent
  callers pin, the one tag that is allowed to move.
- `lumina-w/engineering-standards`: every merged PR is a release, `docs`
  included, because its documents are what the consumers copy. Its version is
  set inside the PR from the PR title (see "Releasing" in its
  `CONTRIBUTING.md`) and `release.yml` tags it after the merge. One PR covers
  one whole part of the standards, so one part means one release.

### Hotfix

There are no hotfix branches. An urgent fix follows the same path,
`dev -> stg -> main`, only faster: a PR into `dev`, then the promotions, with
`stg` running it before `main`. The workflow refuses a release on `main` that
did not pass through `stg`, so a commit made straight on `main` cannot ship.

### Rollback

A rollback redeploys the image of the previous version by its tag (its
recorded digest). It creates no version and moves no tag. The fix then goes
forward as a new PATCH version through the normal path. A rollback across a
schema migration relies on the expand and contract split of the
[Versioning Standard](engineering-standard/versioning-standard.md): the previous
image must still run on the current schema.

### Monorepo

A product monorepo ([Monorepo Standard](engineering-standard/monorepo-standard.md),
pilot) releases each component on its own with the same rules, through the
`components` input of `shared-release-flow.yml`:

- Each component has a name (its folder), the paths that belong to it, its
  version file and its changelog. Its tags are `<name>-vX.Y.Z-rc.N` on `stg`
  and `<name>-vX.Y.Z` on `main`.
- The version of a component is computed from the PRs merged into `dev`
  that changed a file under its paths, since its latest stable tag. A PR
  that touches two folders versions both.
- On `stg` a component gets a new pre-release only when a PR that touches it
  arrived since its last pre-release, so its tag always points at a commit
  whose images CD built.
- On `main` every component with a pending pre-release is released, and one
  `chore(release)` PR into `dev` carries every changelog section, version
  file and `docs/versions.json`. The workflow's concurrency group keeps
  release runs, and so release PRs, in sequence.
- A repository that already had `v*` tags keeps them; the first component
  release starts from a baseline tag (`api-vX.Y.Z`) created on the commit of
  the last `v*` release.

## Changelog

- Each repo keeps one changelog in
  [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) shape at the path the
  workflow input names (default `CHANGELOG.md`; `blog-w` uses
  `docs/CHANGELOG.md`). Its language is the repo's own.
- The workflow writes every `## [X.Y.Z] - YYYY-MM-DD` section. Pre-releases are
  not added to the changelog; their notes live only on the pre-release page.
- Because the notes come from PR titles, a PR title must describe the change
  for a reader of the changelog, not the work done.

## Version file

- If the repo has a version file, the release PR sets it to the released
  version. The default is `package.json` (the `version` field); the workflow
  input `version-file` can name another JSON file with a `version` field, a
  `pyproject.toml` (its `[project] version`), or be empty to skip it.
- The git tag is the source of truth. A build reads its version from the tag
  of the commit it builds (`git describe --tags`), not from the version file.

## What the workflow enforces

- The computed version is valid semantic versioning and its tag does not exist
  yet. Version tags are immutable: never moved, never deleted. The only tag
  that moves is the major tag of `lumina-w/agents`.
- A release on `main` matches the last pre-release on `stg`; if `main` received
  a commit that never reached `stg`, the release fails.
- If a check fails, nothing is created. A bad release is fixed with a new
  PATCH version, never by editing a tag.

## Permissions and security

- The caller job grants `contents: write` and `pull-requests: write` and
  nothing else. Tags and releases use the repo's own `GITHUB_TOKEN`.
- Pull requests (the changelog PR and the `versions.json` PR in the
  product's documentation repository) are opened with a token of the
  organization's GitHub App, **Lumina W Release** (`lumina-w-release`),
  created with `actions/create-github-app-token` from the organization
  variable `RELEASE_APP_CLIENT_ID` and the secret `RELEASE_APP_PRIVATE_KEY`.
  The app holds `contents: write`, `pull-requests: write`, `issues: write`,
  `workflows: write` and `metadata: read`; the last two are for
  engineering-standards' release propagation, which rewrites the callers'
  `.github/workflows` and opens the adoption issues. Two reasons: `GITHUB_TOKEN` cannot write to another
  repository, and a PR it opens does not start CI, so its required checks
  would never run and auto-merge would never fire.
- No personal token is used.
- Only a push to `stg` or `main` creates a version, and only the owner
  promotes to `main`.
- Every input goes through `env:`, never straight into a `run:` script.
- A release made with `GITHUB_TOKEN` does not start other workflows. Nothing in
  the flow depends on the `release` event.

## Adoption

A repo adopts the standard with a `release.yml` caller that runs on push to
`stg` and `main` and calls `shared-release-flow.yml` of
`lumina-w/engineering-standards` ([caller](shared-workflows.md#shared-release-flowyml)).
It replaces the manual `shared-release.yml` caller, whose trigger is
`workflow_dispatch`; until a repo adopts it, its releases stay manual.
