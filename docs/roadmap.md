# Roadmap

Pending work on this repository itself. How each repository adopts the
standards is that repository's own work, done against
[`docs/adoption-checklist.md`](/docs/adoption-checklist.md) and tracked in
that repository's own `docs/roadmap.md`.

## Contents

<!-- toc -->
- [Making this repository private](#making-this-repository-private)
- [Collaborator pages on the documentation site](#collaborator-pages-on-the-documentation-site)
<!-- tocstop -->

## Making this repository private

Postponed (owner decision of 2026-12-06): the repository stays public until
every consumer goes private too, since a public repository cannot call a
reusable workflow stored in a private one. When it happens:

1. The read-only `lumina-w-standards-read` App already exists, installed on
   this repository only, with the organization variable
   `STANDARDS_READ_APP_CLIENT_ID` and secret `STANDARDS_READ_APP_PRIVATE_KEY`.
   `shared-commitlint.yml`, `shared-pr-title.yml` and
   `shared-validate-pr-base.yml` read this repository through it when the
   caller passes the secret.
2. Settings, Actions, General, Access: "Accessible from repositories in the
   lumina-w organization".
3. The Renovate App needs access to this repository for the
   `github>lumina-w/engineering-standards//configs/renovate/default.json`
   preset.
4. Package installs (`github:lumina-w/engineering-standards#<tag>` in pnpm and
   Docker builds) download an anonymous tarball and need an authenticated
   source.
5. `wavival/wavival-coding-config` downloads `docs/claude-instructions.md`
   without a token and needs one that can read this repository. It lives in
   the owner's personal account, where a token of the organization's App
   installations does not reach.

## Collaborator pages on the documentation site

The `docs.luminaw.co` pages that describe the organization's own repositories
(`/standards`, `/agents` and `/organization`) are this
repository's to write, as public summaries built with `@lumina-w/w-ui`.
Blocked until `luminaw-docs` publishes the site (its `docs/roadmap.md`); until
then repo-sync lists the URLs in the drift issue.

The other sites repo-sync reports as missing are tracked by the repository
that serves them:

- `docs.okroot.co`: `docs/` of the `okroot` monorepo.
- `docs.mikairo.co`: `mikairo-docs`.
- `ui.luminaw.co`: `w-ui`.
- `ui.mikairo.co`: `mikairo-ui`.
