# Versioning Standard

- Status: Approved by the owner on 2026-12-05. The product manifest decision
  awaits confirmation (see the
  [Environment Standard](environment-standard.md#pending-owner-confirmation)).
- Scope: every Lúmina W product repository listed in
  [`rules/environments.json`](../../rules/environments.json), its APIs, its
  libraries and everything it deploys.

Everything that is released or deployed carries a version, and every running
environment can say which version it runs. The release mechanics (tag format,
choosing the next version, the changelog and the `Release` workflow) are in
the [release standard](../release-standard.md), which applies to every
repository in this scope.

## Products: deployable repositories

Backends, frontends, pages and documentation sites.

- Each repository has its own semantic version, `vMAJOR.MINOR.PATCH`, computed
  and released automatically from its own changes as the release standard
  defines: a pre-release `vX.Y.Z-rc.N` when a change reaches `stg` and the
  release `vX.Y.Z` when it reaches `main`. Nobody picks a version by hand. Its
  changelog, written by the release workflow, records every version.
- A product release is a manifest in the product's documentation repository
  that lists the exact version of each of its repositories, updated
  automatically by a pull request whenever one of them releases, for example
  `Mi Kairo 1.4 = mikairo-back 1.4.0, mikairo-front 1.4.2, mikairo-page 1.1.0,
  mikairo-docs 1.4.0, mikairo-ui 0.9.0`.
- A container image is tagged with the commit SHA and the version
  (`v1.4.0-rc.1` when it reaches `stg`; the release adds `v1.4.0` to the same
  digest), and is deployed by digest. Each hosted environment records the version and
  digest it runs.
- Every running service exposes its version:
  - a backend answers `GET /api/v1/health` with its version, commit and
    environment, without secrets;
  - a frontend, page or documentation site serves `/version.json` with its
    version and commit, written at build time.

## APIs

- The major version is in the URL: `/api/v1`. A breaking change opens
  `/api/v2`; `/api/v1` keeps working for an announced deprecation period and
  answers with `Deprecation` and `Sunset` headers until it is removed.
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
  Conventional Commits to GitHub Packages on every release-worthy change. A library is never consumed from a branch or a commit.
- Design tokens and components are part of the library version. Renaming or
  removing a token or a component prop is a major change.
- Consumers pin the exact version in their lockfile; Renovate or Dependabot
  proposes upgrades.
- Each published version has its Storybook built from the same commit.

## Everything else that is versioned

| Artifact | How it is versioned |
|---|---|
| Database schema | Sequential migrations, never edited after they merge. A breaking schema change is split into expand and contract releases. |
| Environment contract | `.env.example`. Removing or renaming a variable is a major change; adding a required one is minor. |
| Toolchain | `.python-version`, `.nvmrc` and the exact `packageManager` field. The Dockerfile uses the same versions. |
| Base and service images | Pinned by digest: language runtimes, nginx, PostgreSQL, Redis. |
| Infrastructure and deploy configuration | `compose.yml`, proxy configuration and deploy scripts live in the repository and are versioned with the application. |
| Shared workflows | `lumina-w/agents` by major tag (`@v4`). |
| Standards and the environment registry | This repository's tags. Changing a port or a domain is a new version. |
| Documentation | Documents the version running in `prod` and states which version it covers. |
