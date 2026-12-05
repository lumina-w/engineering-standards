# Release standard

How the Lúmina W product repos version and release. This is the canonical text:
the reusable workflow `shared-release.yml` in
[`lumina-w/agents`](https://github.com/lumina-w/agents) implements it, and each
product repo calls that workflow from a short `release.yml`.

Last updated: 2026-10-02.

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
- The input of the workflow is the version **without** the `v`; the workflow adds
  it.

## Choosing the next version

The increment comes from the Conventional Commit type of every change that
reached `main` since the previous tag. Each PR lands on `dev` with a merge commit that carries its title, so the
PR titles are the source.

| Change | Increment | Example |
|---|---|---|
| `fix`, `perf` | PATCH | `fix(auth): ...` |
| `feat` | MINOR | `feat(ui): ...` |
| Breaking change: a `!` after the type, or `BREAKING CHANGE:` in the body | MAJOR | Removing an API route or changing its response |
| `docs`, `style`, `refactor`, `test`, `build`, `ci`, `chore`, `revert` | none on their own | Ride with the next version |

- The highest level among the changes wins.
- A change that breaks compatibility is, for example: a migration that drops data
  or changes the meaning of a column, removing or renaming a public route or
  environment variable, or changing public URLs.
- While the version is `0.x`, a breaking change raises only the MINOR. `1.0.0` is
  the owner's decision.
- Read the PR titles merged into `dev`, not the history of `main`: promotions
  land on `main` as `chore(deploy): promote ...` commits, which hide the types
  of what they carry.

## Who decides

- **Proposes:** whoever prepares the release, usually Claude. It lists the PRs
  merged since the last tag, applies the table above and proposes the version and
  the changelog section.
- **Decides:** the owner. Nothing is released without the owner confirming the
  version.
- **Creates:** the `Release` workflow, run by hand from the Actions tab.

## Changelog

- Each repo keeps one changelog in
  [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) shape. Its path is an
  input of the workflow (default `CHANGELOG.md`; `blog-w` uses
  `docs/CHANGELOG.md`). Its language is the repo's own.
- Unreleased work goes under an "unreleased" heading at the top.
- Before a release, that section becomes `## [X.Y.Z] - YYYY-MM-DD` and a new,
  empty unreleased section is left above it. This is a normal PR into `dev`.
- The workflow finds the section by its heading `## [X.Y.Z]` and uses its text,
  unchanged, as the release notes. The release is written once, in the changelog.

## Version file

- If the repo has a version file, its version must equal the tag. The default is
  `package.json` (the `version` field); the workflow input `version-file` can name
  another JSON file with a `version` field, or be empty to skip the check.
- Update it in the same PR as the changelog (`npm version X.Y.Z
  --no-git-tag-version` updates `package.json` and `package-lock.json`).

## How a release is made

1. Everything that belongs to the version is merged into `dev` and promoted to
   `main` (`dev -> stg -> main`, the last step by the owner). Only what is on
   `main` is released.
2. The preparer proposes the version and the changelog section. The owner
   confirms.
3. A PR into `dev` turns the unreleased section into `[X.Y.Z]` and updates the
   version file. It is promoted to `main` like any other change.
4. Actions, `Release`, Run workflow: enter the version (and tick `prerelease` if
   it is one). The workflow runs from the default branch of the repo (`dev`) but
   always checks out `main`, so the caller does not need to reach `main` before
   it can be used.
5. Check the release page and that production matches.

## What the workflow enforces

- The version is valid semantic versioning, without the `v`.
- The tag does not exist yet. Tags are immutable: never moved, never deleted.
- The version file (when set) equals the version, on `main`.
- The changelog has a non-empty `## [X.Y.Z]` section, on `main`.
- The tag is created on the head of `main` at that moment, with the release.

If a check fails, nothing is created. A bad release is fixed with a new PATCH
version, not by editing the tag.

## Permissions and security

- The caller job grants `contents: write` and nothing else. The workflow uses the
  repo's own `GITHUB_TOKEN`: no personal token and no organization secret.
- Anyone who can run workflows in the repo (write access) can create a release.
- Every input goes through `env:`, never straight into a `run:` script.
- A release made with `GITHUB_TOKEN` does not start other workflows. Nothing in
  the flow depends on the `release` event.

## Adoption

A repo adopts the standard with a `release.yml` caller on `dev` (its default
branch) that pins `lumina-w/agents/.github/workflows/shared-release.yml@v4`, and a
changelog in the shape above. Adopting it adds no required check to branch
protection: the workflow is run by hand and is not part of any PR.
