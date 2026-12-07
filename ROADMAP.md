# Roadmap

Pending work on this repository itself. How each repository adopts the
standards is that repository's own work, done against
[`docs/adoption-checklist.md`](/docs/adoption-checklist.md) and not tracked
here.

## Contents

<!-- toc -->
- [Authenticated DAST](#authenticated-dast)
- [Making this repository private](#making-this-repository-private)
- [Image tags of a release](#image-tags-of-a-release)
- [Sites that do not exist yet](#sites-that-do-not-exist-yet)
<!-- tocstop -->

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

## Image tags of a release

`shared-release-flow.yml` tags the commits; the
[release standard](/docs/release-standard.md#automatic-release) also asks
that the image built for the `stg` commit is tagged `vX.Y.Z-rc.N` and that
the release on `main` adds `vX.Y.Z` to the same digest. `shared-cd-docker-publish.yml`
does neither yet.

## Sites that do not exist yet

`rules/repo-metadata.json` names websites that are not published:
`docs.luminaw.co` (and its `/agents`, `/standards`, `/coding-config` and
`/organization` pages), `docs.okroot.co`, `docs.mikairo.co`, `ui.luminaw.co`
and `ui.mikairo.co`. repo-sync leaves them unset and lists them in the drift
issue until each responds. The pages under `docs.luminaw.co` that describe
the organization's own repositories are this repository's to write.
