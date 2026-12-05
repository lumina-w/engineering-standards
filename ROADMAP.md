# Roadmap

Pending work for this repo.

## Next

### Finish moving the callers off `lumina-w/agents`

The shared CI/CD and flow workflows, `repo-sync.yml` and the `start-postgres`
action moved here from `lumina-w/agents` on 2026-12-05
([Shared workflows](docs/shared-workflows.md)). Status on 2026-12-05, read
from each repo's `dev` (or `main` for main-only repos):

- Migrated, on `v0.18.1` or later: terracore-docs, okroot-back,
  okroot-front, okroot-page, okroot-docs, blog-w, luminaw-page, luminaw-docs,
  luminaw-os-back, luminaw-os-front, agents, `.github`,
  wavival-coding-config, w-ui. terracore-page and mikairo-ui call this repo
  too, still on `v0.14.0`, with open upgrade PRs.
- Still on `lumina-w/agents/...@v4`: terracore-back, terracore-front,
  mikairo-back, mikairo-front, mikairo-page, mikairo-docs. Their migration
  PRs are in progress in other sessions (the Mikairo ones wait for their
  merge-policy PRs). Release propagation skips a repo until it calls this
  one, so each repo needs this one manual PR and nothing after it.

When no caller in the organization references the moved files, record it
here and in `lumina-w/agents`' README; the `v4` tag of `agents` then stays as
history. Until then, an urgent fix to one of these workflows also needs a
`v4.21.Z` release of `agents`, cut from `v4.21.0`.

### Make the release propagation complete

`propagate-release.yml` (0.18.0) ran for the first time on 2026-12-05: the
upgrade PRs work end to end (w-ui#11 merged on its own once green), and the
16 consumers got the `Adopt engineering-standards v0.18.0` issue. Pending:

1. **The dev agent ignores the adoption issues.** The issue and its
   `dev-ft-ready` label come from the `lumina-w-release[bot]` App, and the
   trigger guard of `agents`' `dev-agent.yml` skips a label set by a bot that
   is not in the organization variable `AGENT_TRUSTED_BOTS`. Adding the bot
   there is an organization change that needs the owner's approval; after
   it, re-label the issues of the repos with a `claude.yml` caller
   (luminaw-os-back#78, luminaw-os-front#46, okroot-back#104,
   okroot-front#103, okroot-page#68, okroot-docs#26). The repos without the
   caller (w-ui, mikairo-ui, agents, `.github`, wavival-coding-config,
   blog-w, luminaw-page, luminaw-docs, terracore-page, terracore-docs) keep
   the issue for a person.
2. **Older upgrade PRs stay open.** When a newer release is propagated, the
   upgrade PR of the previous one is left open (terracore-page and
   mikairo-ui each had two). The workflow should close the open
   `chore/engineering-standards-v*` PRs of older versions in the same repo
   and delete their branches. The three `v0.18.0` PRs it superseded were
   closed by hand (terracore-page#181, luminaw-os-back#77, mikairo-ui#10).
3. **Only `.github/workflows` is upgraded.** Package consumers
   (`github:lumina-w/engineering-standards#vX.Y.Z` in `package.json`, today
   terracore-back) and the copied texts (`.claude/shared-git-flow.md`,
   `.agents/agent-standard.md`) are not touched; adopting them still needs
   an `### Adoption` item or a manual PR.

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
