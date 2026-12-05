# Roadmap

Pending work for this repo.

## Next

### Migrate the callers of the shared workflows from `lumina-w/agents`

The shared CI/CD and flow workflows, `repo-sync.yml` and the `start-postgres`
action moved here from `lumina-w/agents` on 2026-12-05
([Shared workflows](docs/shared-workflows.md)). Every caller still points to
`lumina-w/agents/.github/workflows/<file>@v4`, which stays frozen at
`v4.21.0` and keeps working. The migration, in order:

1. **Release.** Done: `v0.12.0` (the first release that contains the
   workflows and the all-PR auto-merge rule), tagged on 2026-12-05.
   `shared-ci-django.yml` already points its `start-postgres` step at it.
2. **repo-sync.** `BRANCH_PROTECTION_TOKEN` is visible to every repo of the
   organization, and `repo-sync.yml` already ran here (dry run, on the push of
   2026-12-05). Run a dry run from the tag
   (`gh workflow run repo-sync.yml --ref v0.12.0`), compare it with the last
   run in `agents`, and then stop the `agents` copy.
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

### Keep every merge into `stg` and `main` with the owner

Owner decision of 2026-12-05: only the owner merges into `stg` and `main` of
a flow repo, by hand (the `dev -> stg` promotion workflow is the one
automatic exception). That day luminaw-page #47, blog-w #104 and
luminaw-os-front #41 (`stg -> main`) were merged with her account without
her; no auto-merge event or workflow did it, and every Claude Code session on
her machine denied it. Done: 0.19.0 (`rules/flow.json`,
`shared-validate-pr-base.yml` fails while auto-merge is armed on a PR into
`stg` or `main`, `shared-promote-dev-to-stg.yml` refuses any pair but
`dev -> stg`) and wavival-coding-config #9 (the global Claude Code guard runs
on every Bash command and catches `gh pr merge` anywhere, `gh api
.../pulls/N/merge` and the GraphQL merge mutations). Still open:

1. **Callers.** While migrating each caller (above), add `auto_merge_enabled`
   to the `validate-pr-base.yml` types, so the check fails the moment
   auto-merge is armed on a PR into `stg` or `main`.
2. **A separate GitHub identity for agents.** Agents use the owner's token,
   so GitHub cannot tell their merges from hers. Give them a bot account or a
   GitHub App token (`GH_TOKEN` in Claude Code's settings), then restrict who
   may push to `stg` and `main` (the protection's `restrictions`) to the owner
   and the promotion token, applied by repo-sync from `rules/flow.json`.
   Needs the owner to create the account or App.
3. **Find who merged the three PRs.** luminaw-0b never answered; the Claude
   Desktop session and any GitHub MCP server were not checked.

### Finish the automatic release of the main-only repos

`shared-release-main-only.yml` creates the tag, the release and (in
`lumina-w/agents`) moves the major tag on every merge into `main`, and since
0.17.0 opens the `chore(release): vX.Y.Z` PR with the changelog section and
the version file, with the `lumina-w-release` GitHub App and auto-merge.
Still missing:

1. This repo itself: since 0.13.0 its own `release.yml` tags the
   `package.json` version on merge and dispatches repo-sync, so nothing is
   manual, but the version is still bumped by hand in each PR. Once that PR
   exists, switch it to a caller of `shared-release-main-only.yml` and keep
   the repo-sync dispatch.
2. The automatic release of the flow repos (`stg` pre-releases, `main`
   releases), which `shared-release.yml` still does by hand.
