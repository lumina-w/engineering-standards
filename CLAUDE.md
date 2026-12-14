# CLAUDE.md: Engineering Standards

Technical compatibility identity: `@lumina-w/engineering-standards`.

Private npm package with the git conventions of the Lúmina W product repos.
Commands, architecture map and constraints for any agent: @AGENTS.md
`README.md` describes the rules, the architecture, how a product repo installs
it and which repos have it. `CONTRIBUTING.md` has the workflow and the
verification steps. Read both before changing a rule.

## Contents

<!-- toc -->
- [What this repo is](#what-this-repo-is)
- [What it is not](#what-it-is-not)
- [Shared workflows](#shared-workflows)
- [Rules for changes](#rules-for-changes)
- [Verifying](#verifying)
<!-- tocstop -->

## What this repo is

- The single source of truth for the commit format, the protected branches
  and the `dev -> stg -> main` chain of the product repos, and for the
  protection of the main-only repos (`rules/main-only.json`).
- Also the single source of the prose version of that flow,
  `docs/claude-git-flow.md`, copied into each product repo's `CLAUDE.md` as
  `.claude/shared-git-flow.md` and imported with `@.claude/shared-git-flow.md`.
  See "Shared CLAUDE.md text" in `README.md`.
- Also the single source of the agent standard, `docs/agent-standard.md`:
  team rules for any AI agent, copied into each product repo as
  `.agents/agent-standard.md` and read through `AGENTS.md`
  (`templates/agents/`). Personal preferences stay out of it; the owner's are
  in `docs/claude-instructions.md`, whose marker contract with
  `wavival-coding-config` must not change without warning that repo.
- Holds the approved corporate policy baseline in `docs/engineering-standard/`.
- Local enforcement: layer 1 native git hooks (`hooks/`), layer 2 Claude Code
  adapters (`claude-hooks/`), the commitlint config (`commitlint/index.js`)
  and the installer (`setup.sh`). Repository CI checks their contracts.
- Released as git tags `vX.Y.Z` (the first is `v0.2.0`); consumers install a
  tag and their lockfile pins its commit. See "Releasing" in
  `CONTRIBUTING.md`. Since 1.0.0 a change a caller must adapt to is a new
  major version.

## What it is not

- Not the AI agents. The dev agent, the QA agent, the Claude code review and
  the docs sync live in `lumina-w/agents`.
- Not the user-level Claude Code config. That is
  `wavival/wavival-coding-config`, in the owner's personal account, whose
  global branch guard also runs in repos that have this package.

## Shared workflows

- `.github/workflows/` holds, besides this repo's own `ci.yml` and
  `release.yml`, the reusable workflows the product repos call (`shared-*.yml`,
  `automerge-dev.yml`, `automerge-main.yml`, `shared-release-main-only.yml`,
  `delete-merged-branches.yml`, `shared-update-behind-prs.yml`),
  `repo-sync.yml`, `propagate-release.yml`, `merge-release-upgrades.yml` and
  `.github/actions/start-postgres`. They moved here from `lumina-w/agents` on
  2026-12-05, whose `v4` tag stays frozen at `v4.21.0`. Reference:
  `docs/shared-workflows.md`.
- A workflow change ships like any other change: version set from the PR
  title, automatic tag after the merge, then `propagate-release.yml` opens
  one upgrade PR per consumer (refs, verbatim copies, Renovate preset pin,
  Dependabot removal). A change a caller must adapt to is breaking (`!` in
  the PR title); a change consumers should adopt gets an `### Adoption`
  subsection, which becomes a section of the repo's single
  `Adopt engineering-standards` issue.
- Every reusable workflow declares only `on: workflow_call`, keeps
  `permissions` minimal per job, and passes untrusted values (PR titles,
  labels, comments) through `env:`, never into `run:` scripts.

## Rules for changes

- Everything in English: code, comments, hook messages, docs, commits, PRs.
  No em dashes anywhere.
- Commits follow this package's own rules: `<type>(<scope>): <description>`,
  scope mandatory, 72 characters max (a trailing ` (#<number>)` from a squash
  merge does not count). Check a message with
  `bash hooks/guard_commit_format.sh <file>`.
- Branch from `main`, never push to `main`. One PR per part of the
  standards being refined: every change of that part accumulates in it and
  it merges once, so a part is one release and one round of upgrade PRs.
- Branch rules go in `hooks/` only. `claude-hooks/` calls them and translates
  the exit code; its own rules are the working tree ones in
  `guard_branch_scoped_git.sh` and the agent standard ones git cannot see
  (`guard_container_only.sh`, `guard_reply_em_dash.sh`,
  `inject_agent_standard.sh`). The files a consumer commits in
  `.claude/standards/` are listed twice, `VENDORED` in `setup.sh` and in
  `propagate-release.yml`: change both or neither (a test checks it).
  Adapters never emit `allow`; `deny` wins over `ask`; a command that sets `LUMINA_MERGE_CONFIRMED=1` itself is `ask`.
- The type and scope lists, the header limit and the ` (#<number>)` suffix
  pattern exist twice, in `commitlint/index.js` and in
  `hooks/guard_commit_format.sh`. Change both or neither.
- Never bump the version by hand: write changelog entries under
  `## Unreleased`; `version.yml` sets the version from the PR title and
  commits it to the branch (pull before pushing again). `release.yml` tags and
  releases it after the merge (see "Releasing" in `CONTRIBUTING.md`).
- `setup.sh` must stay idempotent and must not replace hooks it did not
  create.
- Scripts target bash and must keep working standalone. Layer 2 needs `jq`.
- No parent-relative paths, here or in the starters
  (`docs/engineering-standard/path-standard.md`); CI runs
  `shared-no-parent-paths.yml` on this repo too.
- Every Markdown file with two or more `##` sections has a generated table of
  contents: run `python3 scripts/docs_toc.py --fix` after editing headings
  (`docs/engineering-standard/documentation-standard.md`), and
  `python3 scripts/docs_check.py --enforce --exclude '^templates/'` must
  pass. The copies of `scripts/docs_toc.py` and `scripts/docs_check.py`
  embedded in `shared-docs-check.yml` must stay identical; a test checks it.
- A rule, installer or adoption change updates `README.md` in the same PR.
- No workflow uses a personal token: each automation mints its own GitHub App
  token (`lumina-w-automerge`, `lumina-w-release`, `lumina-w-repo-sync`) and
  fails with an explicit error when its credentials are missing, never
  falling back to another identity.
- This repo does not track how other repositories adopt it: `docs/roadmap.md`
  holds only its own pending work.

## Verifying

CI checks shell syntax and the Python regression tests. Before a PR, also run
the standalone checks and the throwaway consumer install from
`CONTRIBUTING.md`, and write the commands and results in the PR's test plan.
