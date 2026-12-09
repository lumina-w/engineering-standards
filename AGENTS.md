# AGENTS.md: engineering-standards

Instructions for any AI coding agent working in this repository. What goes in
each section is in the [Documentation
Standard](/docs/engineering-standard/documentation-standard.md#agentsmd).

## Contents

<!-- toc -->
- [Mandatory standard](#mandatory-standard)
- [Project](#project)
- [Commands](#commands)
- [Architecture map](#architecture-map)
- [Conventions](#conventions)
- [Testing](#testing)
- [Constraints](#constraints)
- [Related repositories](#related-repositories)
<!-- tocstop -->

## Mandatory standard

Before any change, read [`docs/agent-standard.md`](/docs/agent-standard.md)
and follow it. This repository holds the canonical file that every other
repository copies as `.agents/agent-standard.md`, so it has no copy of its
own. This file adds only what is specific to this repository and wins over
the standard where they overlap.

This repository is main-only: branch from `main`, one PR per part of the
standards being refined, PR into `main`.

## Project

The engineering standards of Lúmina W, a tooling repository: the policy every
repository follows (`docs/`, `rules/`), the hooks and commitlint config that
enforce it locally, the reusable workflows the repositories call, the
automation that releases and propagates it (`release.yml`,
`propagate-release.yml`, `merge-release-upgrades.yml`, `repo-sync.yml`), the
runner tooling and the project templates.

## Commands

There is no build. Every command runs from the repository root.

| Task | Command |
|---|---|
| Install | `npm ci --ignore-scripts` |
| Test (full suite) | `python3 -m unittest discover -s tests -v && node --test tests/commitlint.test.cjs` |
| Typecheck | None (bash and Python standard library, no type checker) |
| Lint | `for f in hooks/*.sh claude-hooks/*.sh claude-hooks/lib/common.sh setup.sh runners/*.sh runners/*/*.sh schedulers/*/*.sh; do bash -n "$f"; done` |
| Format | `npx prettier@3.9.10 --check docs/agent-standard.md docs/claude-git-flow.md` |
| Docs check | `python3 scripts/docs_check.py --enforce --exclude '^templates/' --metadata rules/repo-metadata.json --repo engineering-standards` |
| Next version | `python3 scripts/next_version.py --title "<PR title>"` |
| Tables of contents | `python3 scripts/docs_toc.py --fix` |

The end-to-end install into a throwaway consumer is in
[CONTRIBUTING.md](/CONTRIBUTING.md#verifying-a-change).

## Architecture map

| Folder | What lives there |
|---|---|
| `rules/` | Policy data: commit format, flow and branch protection, main-only protection, environments, repository metadata |
| `hooks/` | Layer 1: native git hooks, the only place branch rules live |
| `claude-hooks/` | Layer 2: Claude Code adapters that call layer 1 |
| `commitlint/` | The commitlint config, reading `rules/commit-format.env` |
| `.github/workflows/` | This repository's CI and release automation, and the `shared-*.yml` workflows the repositories call |
| `scripts/` | `docs_toc.py`, `docs_check.py` (embedded in `shared-docs-check.yml`) and `next_version.py` |
| `docs/` | The standards: agent standard, git flow, release, runners, shared workflows, the Engineering Standard |
| `runners/` | Self-hosted runner tooling installed on the hosts |
| `schedulers/` | Host timers that dispatch the scheduled workflows GitHub skips |
| `templates/` | Starters, document templates, CODEOWNERS, Renovate and devcontainer files the repositories copy |
| `configs/` | Opt-in shared configurations (Renovate preset) |
| `tests/` | Contract tests for all of the above |

Details in [README.md](/README.md#architecture).

## Conventions

- Never bump the version by hand: changelog entries go under `## Unreleased`
  and `version.yml` sets the version from the PR title.
- A change consumers must act on gets an `### Adoption` subsection in its
  changelog section; one a caller must adapt to is breaking (`!` in the PR
  title).
- The copies of `scripts/docs_toc.py` and `scripts/docs_check.py` embedded in
  `shared-docs-check.yml` stay identical to the scripts.
- The commit type and scope lists live in `commitlint/index.js` and
  `hooks/guard_commit_format.sh`: change both or neither.
- A rule, installer or adoption change updates `README.md` in the same PR.

## Testing

`tests/test_contracts.py` holds the contract tests: workflow structure,
embedded script copies, templates against `rules/`, versioning and the
scripts run against fixture repositories built in temporary directories.
Nothing needs a database, a network service or GitHub credentials.

## Constraints

- Never use a personal token in a workflow: each automation mints its own
  GitHub App token and fails when its credentials are missing, because a
  fallback identity hides which automation acted.
- Never pass untrusted values (PR titles, labels, comments) into `run:`
  scripts; pass them through `env:`, to prevent script injection.
- Never track another repository's adoption here: `docs/roadmap.md` holds only
  this repository's own pending work.
- Never move or delete a release tag: consumers pin them.

## Related repositories

| Repository | What crosses |
|---|---|
| [`agents`](https://github.com/lumina-w/agents) | The AI agents (dev, QA, code review, docs sync); its callers use this repository's flow |
| [`wavival/wavival-coding-config`](https://github.com/wavival/wavival-coding-config) | The owner's personal Claude Code config (personal account); receives `docs/claude-instructions.md` through `sync-instructions.yml` |
| Every repository in `.github/repo-sync.config.yml` | Calls the shared workflows, copies the agent standard and git flow, and gets an upgrade PR on each release |
