# Roadmap

Pending work for this repo.

## Next

### Migrate the callers of the shared workflows from `lumina-w/agents`

The shared CI/CD and flow workflows, `repo-sync.yml` and the `start-postgres`
action moved here from `lumina-w/agents` on 2026-12-05
([Shared workflows](docs/shared-workflows.md)). Every caller still points to
`lumina-w/agents/.github/workflows/<file>@v4`, which stays frozen at
`v4.21.0` and keeps working. The migration, in order:

1. **Release.** Tag `v0.12.0` (the first release that contains the
   workflows and the all-PR auto-merge rule) after this change merges, and run
   `Publish versioned release`. `shared-ci-django.yml` already points its
   `start-postgres` step at `@v0.11.0`, so update it to `@v0.12.0` before
   release.
2. **repo-sync.** Give `engineering-standards` access to the organization
   secret `BRANCH_PROTECTION_TOKEN` (today `agents`, `luminaw-os-back`,
   `luminaw-page`), run a dry run from the tag
   (`gh workflow run repo-sync.yml --ref v0.12.0`) and compare it with the
   last run in `agents`. Then remove `agents` from the secret's access.
   Until this repo has the secret, the daily drift check of `repo-sync.yml`
   fails at its first step.
3. **One PR per caller repo, against `dev`.** Replace
   `lumina-w/agents/.github/workflows/<file>@v4` with
   `lumina-w/engineering-standards/.github/workflows/<file>@v0.12.0`, and
   `lumina-w/agents/.github/actions/start-postgres@v4` likewise. Check names
   stay the same (`<caller job> / <job name>`), so branch protection does
   not change, but confirm it on the PR. The `automerge-dev.yml` caller
   stays on `pull_request` (forks are excluded, so it never needs
   `pull_request_target`). Callers, from the table in
   [Shared workflows](docs/shared-workflows.md#callers-today) plus a fresh
   search (`gh search code 'lumina-w/agents/.github' --owner lumina-w`):
   terracore-back, terracore-front, terracore-page, okroot-back,
   okroot-front, okroot-page, blog-w, luminaw-page, the three `*-docs` repos,
   luminaw-os-back, luminaw-os-front, the Mikairo repos and any `mikairo-ui`.
   Start with one low-risk repo (blog-w or luminaw-page) and wait for its
   promotion to `main` before the rest.
4. **Promotion.** Each PR reaches `stg` and `main` through the normal
   `dev -> stg -> main` chain; a repo is migrated only when no branch of it
   references `lumina-w/agents` for these workflows.
5. **Close.** When no caller in the organization references the moved files,
   record it here and in `lumina-w/agents`' README. The `v4` tag of `agents`
   can then stay as history; nothing needs it.

Until a caller moves, a fix to one of these workflows reaches it only through
a `v4.21.Z` release of `agents`, cut from `v4.21.0`; do that only for an
urgent fix, and land the same fix here.

### Finish the automatic release of the main-only repos

`shared-release-main-only.yml` creates the tag, the release and (in
`lumina-w/agents`) moves the major tag on every merge into `main`. Still
missing from the release standard's "Main-only repositories":

1. The `chore(release): vX.Y.Z` PR with the changelog section and the version
   file, opened with the `lumina-w-release` GitHub App and auto-merge.
2. This repo itself: once that PR exists, replace the manual tag and the
   `Publish versioned release` run with a `release.yml` caller of
   `shared-release-main-only.yml`.
3. The automatic release of the flow repos (`stg` pre-releases, `main`
   releases), which `shared-release.yml` still does by hand.
