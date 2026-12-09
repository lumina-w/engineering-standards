# Workflow catalog

The reusable workflows of the organization live in this repository's
`.github/workflows/` since 2026-12-05, when they moved here from
`lumina-w/agents`. The full reference (inputs, secrets, callers, runner
selection) is [Shared workflows](/docs/shared-workflows.md). Callers pin an exact
release tag of this repository (`@vX.Y.Z`), and `propagate-release.yml` opens
the upgrade PR after each release. The copies in `lumina-w/agents` at the `v4`
reference stay frozen at `v4.21.0`.

This catalog is an inventory: each row says whether the workflow exists and
whether it already meets the standards it serves.

| Status | Meaning |
|---|---|
| released | Exists in this repository and meets its standards |
| gap | Exists, but does not yet meet a rule of a standard; the gap is named |
| legacy | Exists and still works, but a standard replaces it; kept until the replacement is released |
| planned | Required by a standard and not built yet |

## Contents

<!-- toc -->
- [Shared workflows](#shared-workflows)
- [Workflows of this repository](#workflows-of-this-repository)
- [Workflows outside this repository](#workflows-outside-this-repository)
<!-- tocstop -->

## Shared workflows

| Workflow | Purpose | Status |
|---|---|---|
| `shared-ci-django.yml` | Django CI: lint, tests, migration check and Docker build | released: with `test-image-target` the tests run inside the `dev` image; without it, `lint-and-test` keeps the host install for repos that have not adopted the `dev` stage yet |
| `shared-ci-vite-react.yml` | React and Vite CI | released: with `test-image-target` every check runs inside the `dev` image; without it, the host jobs remain for repos that have not adopted the `dev` stage yet |
| `shared-ci-astro.yml` | Astro CI | released: with `test-image-target` every check runs inside the `dev` image; without it, the host jobs remain for repos that have not adopted the `dev` stage yet |
| `shared-ci-node.yml` | Node CI, opt-in for consumers that supply lint, typecheck, test and build scripts and an exact Node version; not a drop-in replacement for the profile-specific workflows | gap: not yet validated on GitHub; installs with `pnpm`, on the host or inside the `dev` image with `test-image-target` |
| `shared-ci-design-system.yml` | Design system CI for `@lumina-w/*-ui` libraries | released: with `test-image-target` every check runs inside the `dev` image; without it, the host jobs remain for repos that have not adopted the `dev` stage yet |
| `shared-release-design-system.yml` | Publishes `@lumina-w/*-ui` libraries to the public npm registry with trusted publishing, `X.Y.Z` on `latest` from `main`; builds in the `build` stage and runs semantic-release in the `dev` stage ([React design system](react-design-system-standard.md)) | released |
| `shared-commitlint.yml` | Commit message check; Renovate and Dependabot commits use the relaxed config | released |
| `shared-pr-title.yml` | Pull request title check; bot titles use the relaxed config | released |
| `shared-validate-pr-base.yml` | Enforces `dev → stg → main` pull request bases | released |
| `shared-promote-dev-to-stg.yml` | Opens the `dev → stg` promotion pull request | released |
| `automerge-dev.yml` | Arms auto-merge on ready pull requests into `dev`; skips forks and dependency bots | released |
| `automerge-main.yml` | Arms auto-merge on ready pull requests into `main` of main-only repos; refuses repos with a `dev` branch or without required checks; skips forks and dependency bots | released |
| `delete-merged-branches.yml` | Deletes merged branches | released |
| `shared-gitleaks.yml` | Secret scanning | released |
| `shared-security-audit-node.yml`, `shared-security-audit-python.yml` | Dependency audits | released |
| `shared-codeql.yml` | Code analysis | released |
| `shared-docs-check.yml` | Fails when a Markdown file with two or more `##` sections has no generated table of contents or an outdated one ([Documentation Standard](documentation-standard.md)) | released: called by this repo's `ci.yml` |
| `shared-no-parent-paths.yml` | Fails on a parent-relative path in any tracked file, a relative import in JavaScript-family and stylesheet files and a relative Python import ([Path Standard](path-standard.md)) | released: called by this repo's `ci.yml` |
| `shared-dast-zap.yml` | DAST with OWASP ZAP: passive baseline or active full scan, refuses an active scan without `non-production: true`, optionally signed in with a test account ([Security Testing Standard](security-testing-standard.md)) | released: not yet called by any repo |
| `shared-cd-docker-publish.yml` | Builds the `runtime` image with the layer cache, scans it with Trivy (fails on fixable `CRITICAL` and `HIGH`, exceptions in `.trivyignore` with an expiry), pushes it to GHCR and returns its digest | released |
| `shared-lighthouse.yml` | Performance budget | released |
| `shared-release-main-only.yml` | Releases a main-only repo on every merge to `main`: computes the version from the merged PR titles, creates the tag and the GitHub release, optionally moves the major tag (`lumina-w/agents`), and opens the `chore(release)` pull request with the changelog and the version file through the `lumina-w-release` GitHub App, with auto-merge | released |
| `shared-release.yml` | Creates the tag and the GitHub release of a version given by hand | legacy: replaced by the automatic release of the flow repos below |
| Automatic release of the flow repos | Computes the version from Conventional Commits, writes the changelog, tags `vX.Y.Z-rc.N` on `stg` and `vX.Y.Z` on `main`, and opens the `versions.json` pull request in the product's documentation repository with a `lumina-w-release` GitHub App token ([release standard](/docs/release-standard.md)) | planned |
| `check-environment` | Validates a repository's hostnames, ports and env files against [`rules/environments.json`](/rules/environments.json) ([environment standard](environment-standard.md)) | planned |
| OpenAPI contract check | Regenerates `openapi.yaml` and fails when it differs from the committed file, and runs `oasdiff` against `dev` to block a breaking change without a new major URL version ([API reference](api-reference-standard.md)) | planned |

The composite action `.github/actions/start-postgres` starts a PostgreSQL
service for CI jobs. Node and Docker workflows accept an optional
`NPM_PACKAGES_TOKEN` secret for private package reads.

## Workflows of this repository

| Workflow | Purpose | Status |
|---|---|---|
| `ci.yml` | This repository's checks | released |
| `automerge.yml` | Arms auto-merge on ready pull requests into `main` | released |
| `release.yml` | Releases this repository when CI passes on a push to `main` whose `package.json` version has no tag yet, then dispatches `repo-sync.yml` from the new tag | released |
| `propagate-release.yml` | After each release, opens the upgrade PR in every repo that calls these workflows and, when the release has an `### Adoption` section, the `dev-ft-ready` issue the dev agent applies | released |
| `repo-sync.yml` | Applies [`rules/flow.json`](/rules/flow.json) to the managed repositories and reports drift; its triggers are in [Shared workflows](/docs/shared-workflows.md) | released |

## Workflows outside this repository

The AI workflows stay in `lumina-w/agents`: `dev-agent.yml`, `qa-agent.yml`,
`shared-claude-code-review.yml` and `docs-sync.yml`. Dependency updates come
from Renovate, configured from [`configs/renovate`](/configs/renovate),
not from a workflow: patch and minor updates at least 3 days old merge
themselves once the required checks pass.

A workflow reference is not a guarantee that the referenced check runs or
blocks integration. Verify the caller, event, permissions, secrets, required
checks and deployment behavior for each repository before adoption.
