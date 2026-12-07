# Roadmap

Pending work on this repository itself. How each repository adopts the
standards is that repository's own work, done against
[`docs/adoption-checklist.md`](/docs/adoption-checklist.md) and not tracked
here.

## Contents

<!-- toc -->
- [Automatic release of the flow repositories](#automatic-release-of-the-flow-repositories)
- [Scheduled workflows that do not run](#scheduled-workflows-that-do-not-run)
- [Authenticated DAST](#authenticated-dast)
- [Making this repository private](#making-this-repository-private)
- [This repository and the documentation standard](#this-repository-and-the-documentation-standard)
- [Checks the documentation standard still lacks](#checks-the-documentation-standard-still-lacks)
<!-- tocstop -->

## Automatic release of the flow repositories

`shared-release-main-only.yml` releases a main-only repository on every merge
into `main`. The flow repositories still release by hand with
`shared-release.yml`: automate the `stg` pre-releases and the `main` releases
the [release standard](/docs/release-standard.md) describes.

## Scheduled workflows that do not run

GitHub runs scheduled workflows on a best-effort basis, and here it skips
most of them:

| Workflow | Schedule | Seen on 2026-12-07 |
|---|---|---|
| `merge-release-upgrades.yml` | Every 20 minutes | 2 runs in 24 hours |
| `repo-sync.yml` (daily dry run) | 12:00 UTC | No run; the last was 2026-12-06 20:16 UTC |

`release.yml` now dispatches the merge job after each release, so upgrades no
longer depend on its schedule. The daily repo-sync dry run still does: the
drift issue (#58) has not been refreshed or closed since 2026-12-06. Give it
a trigger that does not depend on the schedule (for example a dispatch from
`release.yml` or from another workflow that does run), or report when the last
dry run is older than a day.

## Authenticated DAST

`shared-dast-zap.yml` scans what an anonymous visitor reaches. Scanning behind
the login (a test account per environment, its session handed to ZAP) is not
covered yet.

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

- This repository has no `AGENTS.md` and its README does not open with the
  standard title and description, so `ci.yml` calls `shared-docs-check.yml`
  with `check-repository: false` until both are fixed.
- Websites set before their site exists: `docs.luminaw.co` (and its
  `/agents`, `/standards`, `/coding-config`, `/organization` pages),
  `docs.okroot.co`, `docs.mikairo.co`, `ui.luminaw.co` and `ui.mikairo.co`.
