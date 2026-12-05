# Workflow catalog

The reusable workflows of the organization live in this repository's
`.github/workflows/` since 2026-12-05, when they moved here from
`lumina-w/agents`. The full reference (inputs, secrets, callers, runner
selection) is [Shared workflows](../shared-workflows.md). Existing consumers
still call the copies in `lumina-w/agents` at the `v4` reference, frozen at
`v4.21.0`, and must retain those references and secret contracts until their
migration PR is tested ([`ROADMAP.md`](../../ROADMAP.md)).

- Astro CI: `shared-ci-astro.yml`
- React and Vite CI: `shared-ci-vite-react.yml`
- Django CI: `shared-ci-django.yml`
- Node CI: `shared-ci-node.yml`, opt-in for consumers that supply lint,
  typecheck, test and build scripts and an exact Node version; not yet
  released or validated on GitHub, and not a drop-in replacement for the
  profile-specific workflows, security scanning, deployment or release gates
- Commit and pull request title checks: `shared-commitlint.yml` and
  `shared-pr-title.yml`
- Pull request branch validation: `shared-validate-pr-base.yml`
- Promotion and branch hygiene: `shared-promote-dev-to-stg.yml`,
  `automerge-dev.yml` and `delete-merged-branches.yml`
- Branch protection sync: `repo-sync.yml` (runs in this repo, manual)
- Secret scanning: `shared-gitleaks.yml`
- Dependency audits: `shared-security-audit-node.yml` and
  `shared-security-audit-python.yml`
- Code analysis: `shared-codeql.yml`
- Release: `shared-release.yml`, preserving manual product confirmation
- Docker publishing: `shared-cd-docker-publish.yml`
- Performance: `shared-lighthouse.yml`
- Design system CI and release: `shared-ci-design-system.yml` and
  `shared-release-design-system.yml` (for `main`-based `@lumina-w/*-ui`
  packages published to GitHub Packages; Node and Docker workflows also accept
  an optional `NPM_PACKAGES_TOKEN` secret for private package reads)
- Composite action: `.github/actions/start-postgres`

The AI workflows stay in `lumina-w/agents`: `dev-agent.yml`, `qa-agent.yml`,
`shared-claude-code-review.yml` and `docs-sync.yml`.

A workflow reference is not a guarantee that the referenced check runs or
blocks integration. Verify the caller, event, permissions, secrets, required
checks and deployment behavior for each repository before adoption.
