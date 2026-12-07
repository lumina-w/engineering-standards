# Roadmap

Pending work on this repository itself. How each repository adopts the
standards is that repository's own work, done against
[`docs/adoption-checklist.md`](/docs/adoption-checklist.md) and not tracked
here.

## Contents

<!-- toc -->
- [Release propagation beyond workflows](#release-propagation-beyond-workflows)
- [Automatic release of the flow repositories](#automatic-release-of-the-flow-repositories)
- [Authenticated DAST](#authenticated-dast)
- [Renovate's merge identity](#renovates-merge-identity)
- [Making this repository private](#making-this-repository-private)
- [This repository and the documentation standard](#this-repository-and-the-documentation-standard)
- [Checks the documentation standard still lacks](#checks-the-documentation-standard-still-lacks)
<!-- tocstop -->

## Release propagation beyond workflows

`propagate-release.yml` upgrades only the `uses:` references in a consumer's
`.github/workflows/`. A release does not yet reach:

- the package pin, `github:lumina-w/engineering-standards#vX.Y.Z` in
  `package.json` and its lockfile;
- `STANDARDS_REF` in `.devcontainer/install-standards.sh`;
- the copied texts, `.claude/shared-git-flow.md` and
  `.agents/agent-standard.md`.

Until it does, a release that changes them carries an `### Adoption` item.

## Automatic release of the flow repositories

`shared-release-main-only.yml` releases a main-only repository on every merge
into `main`. The flow repositories still release by hand with
`shared-release.yml`: automate the `stg` pre-releases and the `main` releases
the [release standard](/docs/release-standard.md) describes. This repository
also bumps its own version by hand in each PR; `release.yml` then tags it.

## Authenticated DAST

`shared-dast-zap.yml` scans what an anonymous visitor reaches. Scanning behind
the login (a test account per environment, its session handed to ZAP) is not
covered yet.

## Renovate's merge identity

`configs/renovate/default.json` arms platform auto-merge for patch and minor
updates, which merges as `renovate[bot]`, and no `push_allowlist` admits it,
so those merges are refused. Before Renovate is installed, decide one: add its
App to the allowlist of `dev` and main-only `main` in `rules/`, or let the
auto-merge workflows arm its PRs as `lumina-w-automerge`.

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
5. `wavival-coding-config` downloads `docs/claude-instructions.md` without a
   token and needs the App token.

## This repository and the documentation standard

The [Documentation Standard](/docs/engineering-standard/documentation-standard.md)
applies here too, and this repository does not meet it yet:

- no `AGENTS.md`; `CLAUDE.md` holds repository description that belongs in
  `AGENTS.md` and the README, not only critical and Claude-specific notes;
- `README.md` does not follow the template's sections (summary line, badges,
  Overview, Getting started, Documentation, Security, License);
- no `CONTRIBUTING.md` section for who reviews what.

## Checks the documentation standard still lacks

- `shared-docs-check.yml` checks only tables of contents. The required files
  and README sections per kind can now read each repository's kind from
  `rules/repo-metadata.json`.
- Websites still pending in `rules/repo-metadata.json`: the backends, the
  tooling repos, `luminaw-docs`, `okroot-docs` and `mikairo-docs` (no public
  site yet), and the UI libraries (no published Storybook). Each gets its
  collaborator docs page under `https://docs.luminaw.co/` once that site
  exists.
