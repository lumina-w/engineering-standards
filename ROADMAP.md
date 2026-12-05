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
   2026-12-05). The runs that failed with 403 on `agents`, `w-ui` and
   `.github` pass since 19:08 UTC that day, over all 23 targets. Run a dry run from the tag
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
   Progress on 2026-12-05, all merged into `dev`: blog-w#100 and
   luminaw-page#46 (`@v0.12.0`, the dev agent and the Claude review stay on
   `agents`), then luminaw-os-back#69, luminaw-os-front#40, okroot-back#100,
   okroot-front#98, okroot-page#64 and the three `*-docs` repos. Still on
   `agents`: terracore-back, terracore-front, terracore-page and the Mikairo
   repos, whose migration PRs are in progress.
4. **Promotion.** Each PR reaches `stg` and `main` through the normal
   `dev -> stg -> main` chain; a repo is migrated only when no branch of it
   references `lumina-w/agents` for these workflows.
5. **Close.** When no caller in the organization references the moved files,
   record it here and in `lumina-w/agents`' README. The `v4` tag of `agents`
   can then stay as history; nothing needs it.

Until a caller moves, a fix to one of these workflows reaches it only through
a `v4.21.Z` release of `agents`, cut from `v4.21.0`; do that only for an
urgent fix, and land the same fix here.

### Finish rolling out the agent standard

`docs/agent-standard.md` (0.12.0) is the team standard for any AI agent;
each product repo carries it as `.agents/agent-standard.md`, points to it
from `AGENTS.md` and imports it in `CLAUDE.md`. State per repo:
[Agent standard and shared git flow copies](README.md#agent-standard-and-shared-git-flow-copies).
Still missing:

1. Adopt it in terracore-back, terracore-front, terracore-page and the four
   Mikairo repos, one PR each into `dev`, once their workflow migration PR
   has merged (both touch `CLAUDE.md`). Recopy `.claude/shared-git-flow.md`
   from the same tag in the same PR.
2. Register the layer 2 Claude Code hooks in each repo's
   `.claude/settings.json`. That needs this package installed in the repo
   (`setup.sh --claude`), which in turn needs a `package.json` in the Python
   repos and the install to run inside the repo's container, as the
   Container Dependencies Standard requires. Decide the install path per
   stack before opening those PRs.
3. After any change to `docs/agent-standard.md` or `docs/claude-git-flow.md`,
   recopy both into every repo of the table, byte-for-byte, from the new tag.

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
