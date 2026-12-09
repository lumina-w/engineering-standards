# Versioning Standard

- Status: Approved by the owner on 2026-12-05; amended on 2026-12-05 (product
  manifest in the documentation repository, version 1 on reaching production,
  deprecation period, library channels, breaking configuration changes,
  minimal public health).
- Scope: every Lúmina W product repository listed in
  [`rules/environments.json`](/rules/environments.json), its APIs, its
  libraries and everything it deploys.

Everything that is released or deployed carries a version, and every running
environment can say which version it runs. The release mechanics (tag format,
choosing the next version, the changelog and the `Release` workflow) are in
the [release standard](/docs/release-standard.md), which applies to every
repository in this scope.

## Contents

<!-- toc -->
- [Products: deployable repositories](#products-deployable-repositories)
- [APIs](#apis)
- [Libraries](#libraries)
- [Everything else that is versioned](#everything-else-that-is-versioned)
<!-- tocstop -->

## Products: deployable repositories

Backends, frontends, pages and documentation sites.

- Each repository has its own semantic version, `vMAJOR.MINOR.PATCH`, computed
  and released automatically from its own changes as the release standard
  defines: a pre-release `vX.Y.Z-rc.N` when a change reaches `stg` and the
  release `vX.Y.Z` when it reaches `main`. Nobody picks a version by hand. Its
  changelog, written by the release workflow, records every version.
- Every product has a documentation repository, and the product release is a
  manifest in it, `versions.json`, that lists the exact version of each of
  the product's repositories, for example `Mi Kairo 1.4.0 = mikairo-back
  1.4.0, mikairo-front 1.4.2, mikairo-page 1.1.0, mikairo-docs 1.4.0,
  mikairo-ui 1.2.0`. The documentation site shows which product version it
  covers from that file.
- The manifest is updated automatically: when any repository of the product
  releases on `main`, its release workflow opens a pull request in the
  documentation repository with the new version, with auto-merge. On
  pre-releases (`stg`) it records the candidate in a `next` entry.
- The product version rises by the largest increment among its repositories'
  releases since the previous product version: a MAJOR in any repository is a
  MAJOR of the product, otherwise the highest of MINOR and PATCH.
- A product is `1.0.0` when it reaches production, and so is each of its
  repositories (see the release standard's
  [First release](/docs/release-standard.md#first-release)).
- A container image is tagged with the commit SHA and the version
  (`v1.4.0-rc.1` when it reaches `stg`; the release adds `v1.4.0` to the same
  digest), and is deployed by digest. Each hosted environment records the version and
  digest it runs.
- Every running service exposes its version:
  - a backend answers `GET /api/v1/health` with its status and version; the
    commit and the environment are added only for authenticated Lúmina W
    staff, and no secret ever appears;
  - a frontend, page or documentation site serves `/version.json` with its
    version and commit, written at build time.

## APIs

- The major version is in the URL: `/api/v1`. A breaking change opens
  `/api/v2`; `/api/v1` keeps working for the deprecation period and answers
  with `Deprecation` and `Sunset` headers until it is removed.
- The deprecation period is 90 days when anyone outside the product consumes
  the API (another product, an integration, a customer). The internal
  integration contract with Lúmina OS keeps 6 months, as its own standard
  defines. When the product's
  own frontend is the only consumer, the old version is removed once the
  frontend that uses the new one is in `prod`.
- The OpenAPI document is committed in the repository (`openapi.yaml`) and is
  the contract. Its `info.version` is the backend's semantic version.
- CI compares the contract with the one on `dev` (for example with `oasdiff`).
  A breaking change without a new major URL version fails.
- Breaking changes are those the release standard lists: removing or renaming a
  route, field or parameter, changing a type or a meaning, or adding a required
  input.
- Contracts between products (such as `contracts/internal-commercial/v1`) are
  versioned in this repository on their own, and products copy them
  byte-identical, verified by checksum.

## Libraries

UI libraries and any shared package.

- Semantic versions published automatically by semantic-release from
  Conventional Commits to the public npm registry (`registry.npmjs.org`).
  Libraries are main-only repositories: every merge into `main` with a
  versionable change publishes `X.Y.Z` on `latest`; there are no `dev` or
  `stg` branches and no pre-releases. A library is never consumed from a
  branch or a commit.
- Design tokens and components are part of the library version. Renaming or
  removing a token or a component prop is a major change.
- Consumers pin the exact version in their lockfile; Renovate proposes
  upgrades.
- Each published version has its Storybook built from the same commit.

## Everything else that is versioned

| Artifact | How it is versioned |
|---|---|
| Database schema | Sequential migrations, never edited after they merge. A breaking schema change is split into expand and contract releases, and the contract step's PR title carries `!`. |
| Environment contract | `.env.example`. Removing or renaming a variable is a major change and its PR title carries `!`; adding a required one is minor (`feat`). |
| Toolchain | `.python-version`, `.nvmrc` and the exact `packageManager` field. The Dockerfile uses the same versions. |
| Base and service images | Pinned by digest: language runtimes, nginx, PostgreSQL, Redis. |
| Infrastructure and deploy configuration | `compose.yml`, proxy configuration and deploy scripts live in the repository and are versioned with the application. |
| Shared workflows | `lumina-w/engineering-standards` by release tag (`@vX.Y.Z`); callers not yet migrated still pin `lumina-w/agents@v4`, frozen at `v4.21.0`. AI agents: `lumina-w/agents` by major tag. |
| Standards and the environment registry | This repository's tags. Changing a port or a domain is a new version. |
| Documentation | Documents the version running in `prod` and states which version it covers. |
