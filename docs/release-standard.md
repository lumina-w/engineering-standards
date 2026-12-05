# Release standard

How the Lúmina W product repos version and release. This is the canonical text:
a reusable release workflow in this repo's `.github/workflows/` (moved here
from `lumina-w/agents` on 2026-12-05) implements it, and each product repo calls that workflow from a short
`release.yml` (see [Adoption](#adoption)).

Last updated: 2026-12-05. Releases are automatic: nobody picks a version or runs
a workflow by hand.

## Scope

- **Applies to** every product repository listed in
  [`rules/environments.json`](../rules/environments.json). The
  [Versioning Standard](engineering-standard/versioning-standard.md) defines
  what else is versioned (images, APIs, libraries, schema, configuration).
- **Does not apply to** `lumina-w/agents` and `lumina-w/dev-standards`. They are
  consumed by tag, and keep their own tag-only process in their `CONTRIBUTING.md`
  (`vX.Y.Z` on `main`, no GitHub release).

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

Exceptions to automation:

- **Libraries** published to a package registry (the UI libraries) release
  with semantic-release, which applies the same table to the same
  Conventional Commit titles and follows the same branches: a promotion to
  `stg` publishes `X.Y.Z-rc.N` on the `next` dist-tag, a promotion to `main`
  publishes `X.Y.Z` on `latest`, and nothing is published from `dev`. The
  [React Design System Standard](engineering-standard/react-design-system-standard.md)
  covers their channels.

### First release

Being in production is version 1. The first release a repository publishes
on `main` is `v1.0.0`, and the pre-releases on `stg` before it are
`v1.0.0-rc.N`, whatever changes they carry. A repository already in
production on a `0.x` version moves to `v1.0.0` with its next release on
`main`. After that, the table above applies; no repository publishes a new
`0.x` version.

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
  input `version-file` can name another JSON file with a `version` field, or be
  empty to skip it.
- The git tag is the source of truth. A build reads its version from the tag
  of the commit it builds (`git describe --tags`), not from the version file.

## What the workflow enforces

- The computed version is valid semantic versioning and its tag does not exist
  yet. Tags are immutable: never moved, never deleted.
- A release on `main` matches the last pre-release on `stg`; if `main` received
  a commit that never reached `stg`, the release fails.
- If a check fails, nothing is created. A bad release is fixed with a new
  PATCH version, never by editing a tag.

## Permissions and security

- The caller job grants `contents: write` and `pull-requests: write` (for the
  changelog PR) and nothing else. The workflow uses the repo's own
  `GITHUB_TOKEN`: no personal token and no organization secret.
- Only a push to `stg` or `main` creates a version, and only the owner
  promotes to `main`.
- Every input goes through `env:`, never straight into a `run:` script.
- A release made with `GITHUB_TOKEN` does not start other workflows. Nothing in
  the flow depends on the `release` event.

## Adoption

A repo adopts the standard with a `release.yml` caller that runs on push to
`stg` and `main` and pins the automatic release workflow of
`lumina-w/engineering-standards`. That workflow replaces the manual `shared-release.yml@v4`,
whose callers run on `workflow_dispatch`; because the trigger changes, it ships
as a separate workflow and a breaking release. Until a repo adopts it, its releases stay manual as
`shared-release.yml@v4` defines.
