# Roadmap

Pending work for this repo.

## Next

### Migrate the callers of the shared workflows from `lumina-w/agents`

The shared CI/CD and flow workflows, `repo-sync.yml` and the `start-postgres`
action moved here from `lumina-w/agents` on 2026-12-05
([Shared workflows](docs/shared-workflows.md)). Every caller still points to
`lumina-w/agents/.github/workflows/<file>@v4`, which stays frozen at
`v4.21.0` and keeps working. The migration, in order:

1. **Release.** Tag `v0.11.0` (the first release that contains the
   workflows) after this move merges, and run `Publish versioned release`.
   `shared-ci-django.yml` already points its `start-postgres` step at
   `@v0.11.0`, so it only resolves once that tag exists.
2. **repo-sync.** Give `engineering-standards` access to the organization
   secret `BRANCH_PROTECTION_TOKEN` (today `agents`, `luminaw-os-back`,
   `luminaw-page`), run a dry run from the tag
   (`gh workflow run repo-sync.yml --ref v0.11.0`) and compare it with the
   last run in `agents`. Then remove `agents` from the secret's access.
   Until this repo has the secret, the daily drift check of `repo-sync.yml`
   fails at its first step.
   Fix `.github/repo-sync.config.yml` in the same step: it still lists
   `luminaw-os` (renamed to `luminaw-os-back`; `luminaw-os-front` is missing)
   and the four `kairo-*` repos (Mikairo).
3. **One PR per caller repo, against `dev`.** Replace
   `lumina-w/agents/.github/workflows/<file>@v4` with
   `lumina-w/engineering-standards/.github/workflows/<file>@v0.11.0`, and
   `lumina-w/agents/.github/actions/start-postgres@v4` likewise. Check names
   stay the same (`<caller job> / <job name>`), so branch protection does
   not change, but confirm it on the PR. Callers, from the table in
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
