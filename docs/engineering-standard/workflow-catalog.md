# Workflow catalog

The following reusable workflows currently run from the separate
`lumina-w/agents` repository at the `v4` reference. Existing consumers must
retain their references and secret contracts until replacements are tested.
Their source and input definitions are authoritative for current behavior.

- Astro CI: `.github/workflows/shared-ci-astro.yml@v4`
- React and Vite CI: `.github/workflows/shared-ci-vite-react.yml@v4`
- Django CI: `.github/workflows/shared-ci-django.yml@v4`
- Commit and pull request title checks: `shared-commitlint.yml@v4` and
  `shared-pr-title.yml@v4`
- Pull request branch validation: `shared-validate-pr-base.yml@v4`
- Secret scanning: `shared-gitleaks.yml@v4`
- Dependency audits: `shared-security-audit-node.yml@v4` and
  `shared-security-audit-python.yml@v4`
- Code analysis: `shared-codeql.yml@v4`
- Release: `shared-release.yml@v4`, preserving manual product confirmation
- Docker publishing: `shared-cd-docker-publish.yml@v4`
- Design system CI and release: `shared-ci-design-system.yml@v4` and
  `shared-release-design-system.yml@v4` (for `main`-based `@lumina-w/*-ui`
  packages published to GitHub Packages; Node and Docker workflows also accept
  an optional `NPM_PACKAGES_TOKEN` secret for private package reads)

The new `shared-ci-node.yml` in this repository is an additional opt-in npm
workflow. Consumers must supply lint, typecheck, test and build scripts and an
exact Node version. It has not yet been published to a versioned ref or
validated on GitHub. It is not a drop-in replacement for the existing
profile-specific workflows, security scanning, deployment or release gates.

A workflow reference is not a guarantee that the referenced check runs or
blocks integration. Verify the caller, event, permissions, secrets, required
checks and deployment behavior for each repository before adoption.
