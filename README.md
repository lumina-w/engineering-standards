# Lúmina W Engineering Standards

Lúmina W Engineering Standards: git flow, shared CI/CD workflows, agent rules and project templates.

[![CI](https://github.com/lumina-w/engineering-standards/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/lumina-w/engineering-standards/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/lumina-w/engineering-standards)](https://github.com/lumina-w/engineering-standards/releases)
[![License](https://img.shields.io/badge/license-MIT-blue)](/LICENSE)

## Contents

<!-- toc -->
- [Overview](#overview)
- [Stack](#stack)
- [Getting started](#getting-started)
- [What it contains](#what-it-contains)
- [The rules](#the-rules)
  - [Commit messages (`commitlint/index.js` and `hooks/guard_commit_format.sh`)](#commit-messages-commitlintindexjs-and-hooksguard_commit_formatsh)
  - [Branches (`hooks/`)](#branches-hooks)
- [Architecture](#architecture)
- [Rules data files](#rules-data-files)
  - [`rules/commit-format.env`](#rulescommit-formatenv)
  - [`rules/environments.json`](#rulesenvironmentsjson)
  - [`rules/flow.json`](#rulesflowjson)
  - [`rules/repo-metadata.json`](#rulesrepo-metadatajson)
  - [`rules/main-only.json`](#rulesmain-onlyjson)
  - [Earlier governance model](#earlier-governance-model)
- [Access: the repo is public](#access-the-repo-is-public)
- [Installing it in a product repo](#installing-it-in-a-product-repo)
  - [Repos without a root `package.json` (devcontainer install)](#repos-without-a-root-packagejson-devcontainer-install)
  - [Updating a repo to a newer version](#updating-a-repo-to-a-newer-version)
- [Shared CLAUDE.md text](#shared-claudemd-text)
- [Relationship with `lumina-w/agents`](#relationship-with-lumina-wagents)
- [Replaced global hooks](#replaced-global-hooks)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)
<!-- tocstop -->

## Overview

The policy every Lúmina W repository follows and the tools that enforce it.
Technical identity `@lumina-w/engineering-standards`
(repository `lumina-w/engineering-standards`); the npm package name stays
`@lumina-w/dev-standards`. It is the single source of truth for:

- the corporate policy baseline, the [Engineering
  Standard](docs/engineering-standard/README.md), and the specific standards
  under it;
- the git conventions of every repository: the commit message format, the
  protected branches and the `dev -> stg -> main` chain (`rules/`), enforced
  locally by native git hooks (layer 1, `hooks/`), Claude Code adapters
  (layer 2, `claude-hooks/`) and the commitlint config;
- the [agent standard](docs/agent-standard.md) and the [shared git
  flow](docs/claude-git-flow.md) text that each repository copies;
- the reusable workflows the repositories call for the flow, CI/CD, security
  scans and releases ([Shared workflows](docs/shared-workflows.md)), and
  `repo-sync.yml`, which applies the branch protection of `rules/` to every
  managed repository;
- the starters in `templates/` (Astro landing and documentation, React and
  Next.js applications, the React design system, Django backend, Python
  internal tool, infrastructure) and the opt-in [shared
  configurations](configs/README.md).

`lumina-w/agents` keeps only the AI agents. A repository adopts this one
against [`docs/adoption-checklist.md`](docs/adoption-checklist.md); the
adoption is that repository's own work and is not tracked here.

- **Version:** `package.json`. Each release is a `vX.Y.Z` tag on `main`,
  created by `release.yml` after CI (see
  [CONTRIBUTING](CONTRIBUTING.md#releasing)); [CHANGELOG.md](CHANGELOG.md)
  records every change. Callers pin a tag: workflows with `@vX.Y.Z`, the
  package with `github:lumina-w/engineering-standards#vX.Y.Z`, which their
  lockfile pins to the tag's commit. Since `1.0.0` the version follows
  semantic versioning strictly: a change a caller must adapt to is a new
  major version.
- **License:** MIT. The package is `private: true` and is not published to any
  registry; the repository is public (see
  [Access](#access-the-repo-is-public)).

## Stack

| Layer | Technology | Version |
|---|---|---|
| Hooks and installer | Bash, with `jq` for layer 2 | Bash 5 |
| Scripts and tests | Python standard library | 3.12 or later |
| Commit config | commitlint on Node.js | Node 24 |
| Automation | GitHub Actions reusable workflows and GitHub Apps | - |

## Getting started

Prerequisites: Git, Bash, Python 3.12 or later and Node 24.

1. Clone the repository.
2. Run `npm ci --ignore-scripts`.
3. Run the checks listed in [AGENTS.md](/AGENTS.md#commands) before opening a
   PR; [CONTRIBUTING.md](/CONTRIBUTING.md) has the workflow.

A repository that consumes the standards follows
[Installing it in a product repo](#installing-it-in-a-product-repo) instead.

## What it contains

| Path | What it is |
|---|---|
| `commitlint/index.js` | Shared commitlint config, the package's `main` entry. Consumers extend `@lumina-w/dev-standards/commitlint`. Reads `rules/commit-format.env`. |
| `hooks/` | Layer 1: native git hooks (`commit-msg`, `pre-commit`, `pre-push`, `pre-merge-commit`). Each one also runs standalone. `guard_commit_format.sh` reads `rules/commit-format.env`. |
| `claude-hooks/` | Layer 2: Claude Code `PreToolUse` adapters that apply layer 1 to the commands an agent runs, plus `settings.json` with the registration to copy. |
| `husky-templates/` | Forwarding blocks for Husky and for native hooks that already exist in a repo. |
| `rules/` | Machine-readable single source of the policy other files enforce: `commit-format.env` (types, scopes, header length), `flow.json` (branches, checks, branch protection) and `environments.json` (environments, service roles, local hostnames and ports, database port blocks and hosted domains of every product, defined by `docs/engineering-standard/environment-standard.md`). See [Rules data files](#rules-data-files). |
| `setup.sh` | Installer: detects the repo's hook manager and wires layers 1 and 2. |
| `.github/workflows/`, `.github/actions/` | The reusable workflows and actions the product repos call (`shared-*.yml`, `automerge-dev.yml`, `automerge-main.yml`, `shared-release-flow.yml`, `shared-release-image-tags.yml`, `shared-release-main-only.yml`, `delete-merged-branches.yml`, `shared-update-behind-prs.yml`, `start-postgres`), `repo-sync.yml` with `.github/repo-sync.config.yml`, `propagate-release.yml` (opens the upgrade PR and the adoption issue in every consumer after each release), `merge-release-upgrades.yml` (merges those upgrade PRs as `lumina-w-release` once green), and this repo's own `ci.yml` and `release.yml`. Reference: [`docs/shared-workflows.md`](docs/shared-workflows.md). |
| `docs/roadmap.md` | Pending work on this repository itself. |
| `docs/claude-instructions.md` | Canonical copy of the owner's global Claude Code instructions: how the owner works (language, branches, commits, PRs, tests, docs, merges). The `lumina-w/agents` dev and QA agents read it before every run. Below its marker line it is a byte-for-byte copy of `claude/CLAUDE.md` in `wavival/wavival-coding-config` (the owner's personal account), whose `check-instructions.sh` fails when they differ. Prose, not machine-readable. |
| `docs/agent-standard.md` | Team-wide standard for any AI coding agent (Claude Code, Codex, Cursor, Copilot, Gemini) on any person's machine or in CI: branches, commits, verification, collision checks, PRs, merge limits, docs, enforcement layers and how a collaborator sets up a clone. Product repos carry a byte-for-byte copy as `.agents/agent-standard.md`, read through `AGENTS.md`. Holds team rules only; the owner's personal preferences stay in `docs/claude-instructions.md`. Prose, not machine-readable. |
| `templates/agents/` | `AGENTS.md` and `CLAUDE.md` templates for every repo: `AGENTS.md` points every agent to `.agents/agent-standard.md` and is the only place the repo's commands are written; `CLAUDE.md` imports it, the standard and the shared git flow, plus only critical and Claude-specific notes. |
| `docs/claude-git-flow.md` | Canonical text of the `CLAUDE.md` "Shared git flow" section, prose for a human or an agent, not machine-readable. See [Shared CLAUDE.md text](#shared-claudemd-text). |
| `docs/engineering-standard/path-standard.md` | The path rule every repo follows, this one included: imports through the `@/` alias, Markdown links from the repository root, never a parent-relative path; enforced by `shared-no-parent-paths.yml` and the ESLint configs. |
| `docs/engineering-standard/documentation-standard.md` | How documentation is written in every repo, this one included: the files each kind of repository has, what goes in `README.md`, `AGENTS.md`, `CLAUDE.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md` and `docs/`, the license rule (proprietary unless not exclusive to a product, then MIT), and a generated `## Contents` table in every Markdown file with two or more `##` sections (`CHANGELOG.md` exempt), written by `scripts/docs_toc.py --fix`; links, `.env.example`, documented commands, required files and README data checked by `scripts/docs_check.py`; both run by `shared-docs-check.yml`. |
| `templates/docs/` | Starting points for that standard: `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `licenses/PROPRIETARY` and `licenses/MIT`, and `docs/architecture.md`, `docs/adr/000-template.md` and `docs/runbooks/template.md`. |
| `docs/adoption-checklist.md` | What to test in a repository to call it adopted: the end-to-end flows per area (agent text, enforcement layers, paths, PR flow, promotion, delivery, containers, agents, propagation, environment, runners). Prose, not machine-readable. |
| `docs/release-standard.md` | Canonical release standard of the product repos: automatic releases computed from the PR titles that reach each branch (`vX.Y.Z-rc.N` on `stg`, `vX.Y.Z` on `main`), tag and version format, the generated changelog and the workflow checks. Implemented by `shared-release-flow.yml` (flow repos) and `shared-release-main-only.yml`; repos that have not adopted it keep the manual `shared-release.yml`. Prose, not machine-readable. |
| `docs/runner-standard.md` | Canonical GitHub Actions runner standard: organization-level runner groups per product, build and deploy runner rules, public versus private repos, naming, registration and the adoption state. Applied through the `runner-label` input of the `lumina-w/agents` workflows. Prose, not machine-readable. |
| `runners/register-deploy-runner.sh` | Registers or migrates a product deploy runner on the VPS at the organization level, as `docs/runner-standard.md` prescribes. Run by the owner as root; reads the registration token without echoing it. Not part of the installed hooks. |
| `runners/listener.sh` | One slot of an ephemeral runner, shared by the image and build runners (`KIND=image` or `build`): registers one just-in-time runner per job and runs it in a `--rm` container, with the per-product caches when `CACHE=1`. |
| `runners/build-runner/` | Build runner (light jobs) of a product or of the shared `web` pool: `install.sh` (checks the user's rootless Docker, builds the runner image with its weekly rebuild and cache reset, replaces the old `gha-listener-<product>.service` and starts one systemd unit per slot), `rebuild.sh`, the runner `Dockerfile` and its `entrypoint.sh`. Ephemeral runners `[self-hosted, build, <product>]` with no Docker engine, as `docs/runner-standard.md` prescribes. |
| `runners/image-runner/` | Image runner of a product: `install.sh` (installs sysbox, the `gha-image` user, the runner image with its weekly rebuild timer and one systemd listener per slot), `rebuild.sh`, the runner `Dockerfile` and its `entrypoint.sh`. Ephemeral runners `[self-hosted, image, <product>]` with their own Docker engine, for the Docker jobs of private repos, as `docs/runner-standard.md` prescribes. Run by the owner as root on the build host. Not part of the installed hooks. |
| `schedulers/dispatch/` | Systemd timers and `dispatch.sh` that start the daily repo-sync dry run and the hourly `merge-release-upgrades.yml` as the `lumina-w-scheduler` App, because GitHub skips most scheduled runs here. Installed by the owner as root on the build host ([README](schedulers/dispatch/README.md)). |
| `docs/internal-product-integration/` | Internal Product Integration Standard (LW-STD-IPI 1.2.0): how products expose commercial and operational data to Lúmina OS. Holds the standard, the commercial model, the data governance policy, the threat model, the ADRs and the per-product compliance checklist. Prose, not machine-readable. |
| `contracts/internal-commercial/v1/` | OpenAPI 3.1 contract of that standard (`openapi.yaml`) and its checksum (`SHA256SUMS`). Products copy both byte-identical. |

The only runtime dependency is `@commitlint/config-conventional` (`^21`).
Layer 2 needs `jq`.

## The rules

### Commit messages (`commitlint/index.js` and `hooks/guard_commit_format.sh`)

- Format: `<type>(<scope>): <description>`, scope mandatory.
- Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`,
  `ci`, `chore`, `revert`.
- Scopes: `api`, `ui`, `db`, `auth`, `ci`, `deploy`, `docs`, `config`,
  `tests`, `security`, `deps`, `core`, `seo`, `a11y`, `billing`, `release`.
- Header of 72 characters at most, not counting a trailing ` (#<number>)`
  (see below). Body line length is not limited.
- The git hook checks the same format (plus lowercase after `: ` and no
  trailing period) and also bans the em dash, which commitlint does not
  check. It skips messages generated by git (Merge, `Revert "..."`,
  `fixup!`/`squash!`/`amend!`).

The type and scope lists live once, in `rules/commit-format.env`; both
`commitlint/index.js` (for CI) and `hooks/guard_commit_format.sh` (for when
commitlint does not run) read that file instead of hardcoding their own copy.
It is a plain `KEY=value` file, not JSON: `hooks/guard_commit_format.sh`
sources it directly with no new dependency, and `commitlint/index.js` parses
it with nothing beyond `fs.readFileSync`, since layer 1 must keep running
with nothing beyond bash. The header-shape checks that are not policy data
(the `<type>(<scope>): <description>` shape itself, lowercase after `: `, no
trailing period, no em dash, the ` (#<number>)` suffix pattern) stay written
once per language in each script, since a regex is not portable between a
POSIX bash pattern and a JS one; they are kept in sync by inspection, same as
before.

**Why the PR number does not count toward the 72 characters (since 0.2.0).**
Until 0.8.0 PRs were squash-merged, and GitHub appends ` (#<number>)` to the PR title to
build the commit that lands on the base branch. A PR title of up to 72
characters passed `shared-pr-title.yml`, and its squash commit then failed
`shared-commitlint.yml` on the push: in terracore-back that turned commit lint
red on `dev`, `stg` and `main` (headers of 73 to 78 characters, all within 72
without the suffix). Two options were weighed:

- Raise the limit to 80 (72 plus ` (#NNNN)`, 8 characters). Rejected: the PR
  title is checked against the same config, so it could grow to 80 and its
  squash commit to 88, and the same failure would come back.
- Do not count the suffix. Chosen: the part a person writes stays at 72 in the
  PR title, the squash commit and a local commit alike.

commitlint turns off its `header-max-length` and applies
`header-max-length-no-pr-suffix`, a rule of this package's own (an inline
plugin in `commitlint/index.js`) that measures the header after removing one
or more trailing ` (#<number>)`. More than one appears when a squash commit is
squashed again, as in a `stg -> main` promotion. The hook strips the same
pattern before counting. Nothing else about the header changes: a
` (#<number>)` in the middle of the header still counts.

`billing` was added as a scope in 0.2.0: terracore-back already had a commit
with it (`fix(billing): ...`), which failed lint when it reached `stg` and
`main`. `release` was added in 0.17.0 for the `chore(release): vX.Y.Z` PR
that the release workflows open.

### Branches (`hooks/`)

- No direct commits on `dev`, `stg` or `main`.
- Pushes: `dev` accepts any branch, `stg` only from `dev`, `main` only from
  `stg`. Deleting `stg` or `main` is blocked.
- Every merge needs `LUMINA_MERGE_CONFIRMED=1` in the environment, and must
  also respect the chain above.

## Architecture

The branch rules live in one place, layer 1. Layer 2 translates them; its
rules of its own are the working tree rules in `guard_branch_scoped_git.sh`,
which have no native git hook, and the agent standard rules no git hook can
see (`guard_container_only.sh`, `guard_reply_em_dash.sh`,
`inject_agent_standard.sh`).

**Layer 1: native git hooks (`hooks/`).** Each script is a git hook and can also run on its own (standalone); `exit 0` allows and `exit 1` blocks.

- `guard_commit_format.sh` (`commit-msg`): format `<type>(<scope>): <description>`, closed lists of types and scopes, lowercase after `: `, no trailing period, header of 72 characters at most not counting a trailing ` (#<number>)`, no em dash. It does not check the format of messages generated by git (Merge, `Revert "..."`, `fixup!`/`squash!`/`amend!`).
- `guard_protected_commit.sh` (`pre-commit`): no direct commits on `dev`, `stg` or `main`. Concluding a conflicted merge is not a direct commit: it is validated as a merge.
- `guard_push_chain.sh` (`pre-push`): `dev` accepts pushes from any branch, `stg` only from `dev` and `main` only from `stg`. Pushing the same branch (`stg:stg`) is allowed if every new commit is already in the required source branch. Deleting `stg` or `main` is blocked.
- `guard_no_em_dash.sh` (called by `guard_protected_commit.sh`, and standalone with `--staged`, `--range A..B` or `--stdin`): no added line contains the em-dash (U+2014). Lines written before the rule do not block.
- `guard_merge_confirmation.sh` (`pre-merge-commit`): every merge is blocked unless the environment has `LUMINA_MERGE_CONFIRMED=1`. It first applies the `dev -> stg -> main` chain to what is being merged; the confirmation does not lift that rule.

Confirming a merge:

```sh
LUMINA_MERGE_CONFIRMED=1 git merge --no-ff feature/x
```

**Layer 2: Claude Code adapters (`claude-hooks/`).** `setup.sh` copies them, with the layer 1 scripts and `rules/` files they call, into the consumer's `.claude/standards/`, committed, so they run in every clone, worktree and cloud session without an install; the release upgrade PR (`propagate-release.yml`) refreshes the copy and its registration, and `shared-agent-standard.yml` fails a PR whose copy is missing, edited or unregistered. Before 4.0.0 they were git-ignored symlinks in `.claude/hooks/`, which never existed in a worktree or a cloud session; `setup.sh` and the upgrade PR remove them and their registrations.

Agent standard hooks:

- `guard_container_only.sh` (`PreToolUse`, `Bash`): the project toolchain (`pnpm`, `npm`, `npx`, `node`, `vitest`, `eslint`, `prettier`, `playwright`, `uv`, `pip`, `pytest`, `python -m pytest`, `manage.py` and the like) never runs on the host. `deny` in a repo with a Compose file, with the `docker compose run` or `exec` command to use; `ask` in a repo without one. A segment run by `docker` or `podman` is never checked; a `bash -c` script is. Inside a container, and in a remote or CI session without Docker, it allows.
- `guard_no_em_dash.sh` (`PreToolUse`, `Bash|Write|Edit|MultiEdit|NotebookEdit`): `deny` when the text the tool would write or run contains the em-dash. To search for it, spell it as an escape (`grep -P '\x{2014}'`).
- `guard_reply_em_dash.sh` (`Stop`): a chat reply with the em-dash is sent back to be rewritten, once.
- `inject_agent_standard.sh` (`SessionStart`, every source including `compact`): adds the whole `.agents/agent-standard.md` and the state of the repo's Docker environment to the session context.

Git hook adapters, `PreToolUse` with the `Bash` matcher. They read the Claude Code JSON, locate each `git commit`, `git push`, `git merge` or `gh pr merge` in the command, call the matching layer 1 script and translate its result:

- `guard_protected_commit.sh`: `git commit` -> `guard_protected_commit.sh`.
- `guard_branch_scoped_git.sh`: `git push` -> `guard_push_chain.sh`, with the refs the push would send, plus the working tree rules below.
- `guard_merge_confirmation.sh`: `git merge` and `gh pr merge` -> `guard_merge_confirmation.sh`.

Result:

- Script with `exit 1`: `deny`, with the script's message as the reason.
- Script with `exit 0`: no decision; Claude Code's normal permission flow applies. They never emit `allow`.
- `ask` when the result cannot be known without running the command (variables, `bash -c`, a branch change earlier in the same command), when the command itself sets `LUMINA_MERGE_CONFIRMED=1`, because an agent cannot confirm its own merge, and for the working tree rules.
- `gh pr merge` only goes through the confirmation; its base branch is validated by `shared-validate-pr-base.yml` (see [Shared workflows](docs/shared-workflows.md)) in CI.

Working tree rules of `guard_branch_scoped_git.sh`. They always `ask`, never `deny`: they are legitimate commands that must not run without a person seeing which branch they land on.

- `git stash`, except `list` and `show`.
- `git checkout` / `git switch` that changes branch. Creating a branch (`-b`, `-c`) or restoring files after `--` does not count.
- `git reset --hard`, `--merge` or `--keep`.
- `git branch -d` / `-D` and `git worktree remove`.
- Creating a branch (`checkout -b`, `switch -c`, `branch <name>`, `worktree add -b`) while other worktrees are active, or from a start point other than `dev`, in repos that have a `dev` branch.
- `git commit` while other worktrees are active.
- Repos under `$HOME/Projects/fluidattacks` are always out of scope.

When a command triggers both a `deny` and an `ask`, `deny` wins.

The adapters apply the rules even when the command uses `--no-verify`, which skips layer 1.

## Rules data files

`rules/commit-format.env`, `rules/flow.json`, `rules/main-only.json`,
`rules/repo-metadata.json` and `rules/environments.json` are the machine-readable
single source of the policy this package and its shared workflows enforce. A
consumer or a workflow reads one of these files; it never keeps its own copy
of the values in it.

### `rules/commit-format.env`

Covered above, in [Commit messages](#commit-messages-commitlintindexjs-and-hooksguard_commit_formatsh).

### `rules/environments.json`

The registry of the [Environment Standard](docs/engineering-standard/environment-standard.md):
the four environments, the service roles and their local port ranges, and per
product its repositories with their role, local port (`{role}.{product}.localhost:{port}`),
database port block and `stg` and `prod` URLs. Reserved entries hold ports for
repositories that do not exist yet. `tests/test_contracts.py` rejects port
collisions, ports outside their role's range and overlapping database blocks.

### `rules/flow.json`

The `dev -> stg -> main` chain, each branch's protection and merge method,
the required checks, and the repo settings the flow depends on (auto-merge,
delete-head-branches, allowed merge methods per branch). This repo's
`repo-sync.yml` applies the released version of this file (and of
`rules/main-only.json`) to every managed repo with each release tag
`vX.Y.Z` that changes the policy, so a policy change reaches the repos with
the release that contains it (releases that change no policy skip the apply,
since 0.30.1). A daily dry run compares the latest release with every
managed repo and reports differences in an issue, without changing anything.

Two things worth knowing before reading it:

- **Enforcement mechanism.** The managed product and documentation repos use
  classic branch protection. The policy requires pull requests without human
  approvals, applies protection to administrators, and blocks force pushes
  and deletion. The sync workflow applies the settings per branch after its
  dry-run output has been reviewed.
- **Who can merge (`push_allowlist`, since 0.22.0 and 0.25.0).** Every
  protected branch restricts pushes and merges, administrators included:
  `main` of a flow repo admits only the owner; `stg` also admits the
  `lumina-w-automerge` App, which runs the scheduled promotion; `dev` and
  main-only `main` admit the owner, the `lumina-w-automerge` App, which arms
  auto-merge, and the
  `lumina-w-release` App. AI agents act as the `luminaw-agents` App, which no
  branch admits: they open PRs and never merge or arm auto-merge.
- **Owner review of CI changes (`require_code_owner_reviews`, since
  0.29.0).** On `dev` and main-only `main`, a PR that changes
  `.github/workflows/`, `.github/actions/` or `CODEOWNERS` waits for the
  owner's approval, so a workflow an agent writes never auto-merges. repo-sync
  turns it on per branch only once that branch has the
  `templates/codeowners/CODEOWNERS` copy as `.github/CODEOWNERS`. The
  engineering-standards upgrade PRs are exempt: `lumina-w-release` opens them,
  arms their auto-merge and is the one bypass app (`pull_request_bypass_apps`).
- **`required_checks` is per branch, not one list for all three (since
  0.5.0).** `dev` is where fresh commits land and keeps the full gate: title,
  base direction, commit format, secret scan, the stack's CI, plus the
  Python/Node security audits and CodeQL. `stg` and `main` only receive
  already-gated merge commits promoted from the chain, so they require
  `validate-base`, `ci / gate` and Gitleaks. Each check still assumes the migrated
  shape: every product repo's stack CI caller job is named `ci` (calling one
  of the `shared-ci-*.yml` workflows, each ending in a job named
  `gate`), secret scanning is `shared-gitleaks.yml`, and the security audits
  and CodeQL are wired up as `audit` and `analyze` caller jobs. A repo not
  yet in that shape does not match a given check; the sync workflow skips
  what it cannot find on a branch, rather than leaving it permanently
  unmergeable. `audit / bandit` and `analyze / analyze` are non-blocking by
  default in their own reusable workflow (job-level `continue-on-error`), so
  requiring them only guards against the job not running at all; `audit /
  pip-audit` is blocking by default, so requiring it also blocks a merge on
  an unpatched CVE it can fix. Node's security audit workflow templates its
  job name on the package manager it runs (`npm-audit` or `pnpm-audit`), so
  `dev`'s list carries both `audit / npm-audit` and `audit / pnpm-audit`
  (since 0.6.0): a repo only ever wires up the one matching its own
  lockfile, and the sync workflow skips the other the same way it skips any
  check whose shared workflow isn't called there. The `required_baseline_checks`
  list is the minimum required per branch; synchronization skips a branch
  until every check in that list is detected.

### `rules/repo-metadata.json`

The GitHub About of every managed repo and its custom properties, applied by
`repo-sync.yml` with each release that changes it: the description
(`<Product> <Component>: <summary>`), the website, the topics (`luminaw`,
the product, the type, the category, the stack and up to four custom ones),
private vulnerability reporting (always on) and the custom properties
`product`, `kind`, `flow` and `lifecycle`. Every repository has its own
website, even before it is live. Rules and format:
[Documentation Standard, "Repository metadata"](/docs/engineering-standard/documentation-standard.md#repository-metadata).

### `rules/main-only.json`

The protection and repo settings of the main-only repos, the ones with no
`dev` or `stg` that integrate directly into `main`. Every repo in the
organization belongs to exactly one of the two kinds, as listed in
`.github/repo-sync.config.yml` (owner decision of 2026-12-05):

| Kind | Repos | Default branch | Policy |
|---|---|---|---|
| Flow (`dev -> stg -> main`) | every product's back, front, page and docs repos (`repos`) | `dev` | `rules/flow.json` |
| Main-only | shared UI libraries (`w-ui`, `mikairo-ui`), `engineering-standards`, `agents`, `.github` (`main_only_repos`) | `main` | `rules/main-only.json` |
| Flow, personal account | `wavival/wavival.dev`, `wavival/nullbreach`, `wavival/wavival-os` (`personal_repos`, owner decision of 2026-12-07) | `dev` | `rules/flow.json`, minus the organization-only features (see below) |
| Main-only, personal account | `wavival/wavival-coding-config` (an `owner/name` entry of `main_only_repos`, owner decision of 2026-12-09) | `main` | `rules/main-only.json`, minus the organization-only features (see below) |

The personal repos stay in the owner's account. They all share one owner,
since one token is minted for it:

- The three Apps (`lumina-w-automerge`, `lumina-w-release`,
  `lumina-w-repo-sync`) are installed there for those repos only.
- GitHub offers some features to organizations only, so these repos get no
  push allowlist on `stg` and `main`, no review bypass for `lumina-w-release`
  (the owner reviews the upgrade PRs that touch workflows), no custom
  properties and no managed About.
- `repo-sync.yml` copies the organization's shared Actions secrets and
  variables into them, since those never reach a repo outside the
  organization.
- Their callers pass secrets by name, never with `secrets: inherit`, which
  only works within one organization (see `docs/shared-workflows.md`).

Every long-lived branch is always protected: `dev`, `stg` and `main` of a flow
repo, `main` of a main-only repo. `main` of a main-only repo requires a pull
request (no approvals), applies to administrators, blocks force pushes and
deletion, must be up to date before a merge, and allows merge commits only. Only the
owner's token (the auto-merge workflow's) and the `lumina-w-release` App may
merge into it (`push_allowlist`).
Its required checks are the shared title, commit, secret scan and audit
checks that `main`'s own workflows call, plus the repo's own jobs (its CI,
the default CodeQL setup) that `main` already requires or that
`extra_required_checks` lists. A new repo goes into one of the two lists in
the same PR that creates it, and `repo-sync.yml` protects it from then on.

### Earlier governance model

`rules/flow.json` folds in and supersedes the branch-protection model that used to
live as `docs/GOVERNANCE.md` in `terracore-page`, written before this project
had a place to centralize it. That document's CI/CD standard (explicit
`permissions:`, `concurrency: cancel-in-progress`, `timeout-minutes`, a
single source for the runtime version, fail-fast job ordering) is unchanged
and applies to the reusable workflows in `.github/workflows/`; its
licensing and per-repo governance-file sections were never flow policy and
belong wherever each repo keeps its own docs.

## Access: the repo is public

The repo has been public since 2026-12-04, so installing the package needs no
credential. A consumer's `package-lock.json` may still resolve it as
`git+ssh://git@github.com/lumina-w/engineering-standards.git#<commit>`; npm
fetches a public GitHub dependency over HTTPS anyway (checked with SSH
disabled and no key on 2026-12-06).

- **No deploy key.** No workflow reads this repository with a key; since
  1.0.0 no shared workflow declares `DEV_STANDARDS_DEPLOY_KEY`.
- **When this repo goes private** (the owner's plan), CI reads it with a
  read-only GitHub App token, never with a personal key. Since 0.28.0
  `shared-commitlint.yml`, `shared-pr-title.yml` and
  `shared-validate-pr-base.yml` mint one when the organization variable
  `STANDARDS_READ_APP_CLIENT_ID` is set and the caller passes the secret
  `STANDARDS_READ_APP_PRIVATE_KEY`, scoped to this repository with
  `contents: read`, and point every git URL of this repo at it (clones and
  npm's `git+ssh` dependencies). What else must be ready before the switch is
  in `docs/roadmap.md`, "Making this repository private".

## Installing it in a product repo

From the product repo root, on a branch created from `dev`:

1. **Add the dependency.** Node and npm are needed even in a Python repo
   (or use the devcontainer install below in a repo without a root
   `package.json`).

   ```json
   {
     "private": true,
     "devDependencies": {
       "@lumina-w/dev-standards": "github:lumina-w/engineering-standards#v1.0.0"
     }
   }
   ```

   Run `npm install` and commit both `package.json` and `package-lock.json`.
   The lockfile pins the commit of that tag.

2. **Point commitlint at the shared config.** Replace the local rules in
   `.commitlintrc.json` with:

   ```json
   { "extends": ["@lumina-w/dev-standards/commitlint"] }
   ```

3. **Install the hooks (every developer, on every clone).** With `--claude`,
   commit the `.claude/standards/` and `.claude/settings.json` it writes, and
   call `shared-agent-standard.yml` on `pull_request` (see
   [Shared workflows](docs/shared-workflows.md#shared-agent-standardyml)).

   ```sh
   bash node_modules/@lumina-w/dev-standards/setup.sh
   ```

   Options:

   - `--manager=auto|none|lefthook|husky`: forces the manager instead of detecting it (`auto` by default).
   - `--claude`: creates `.claude/` if it does not exist and installs and registers layer 2.

   What it does for each detected manager:

   - **No manager** (native hooks): creates one symlink per event in the git hooks directory (`.git/hooks` or `core.hooksPath`) pointing to `hooks/`. If the event already has its own hook, such as the native `pre-push`, it inserts the forwarding block at the top and keeps the rest; the existing hook still receives the same stdin.
   - **lefthook** (`lefthook.yml`): generates `lefthook-lumina.yml` with the forwarding commands, adds it to the config `extends` and runs `lefthook install`. With lefthook the branch guard also runs on `commit-msg`, because lefthook skips `pre-commit` jobs when nothing is staged.
   - **Husky** (`.husky/`): inserts the forwarding block at the top of `.husky/<event>`, or creates the file if it does not exist.
   - Both Husky and lefthook present: it stops and asks for `--manager`.

   Layer 2, if `.claude/` exists or `--claude` is used: creates symlinks of
   `claude-hooks/` in `.claude/hooks/` and registers them in
   `.claude/settings.json` (step 5).

   `setup.sh` is idempotent: running it again duplicates nothing. The package
   has no install script, so `npm install` alone does not install any hook.

4. **Ignore the generated symlinks.** They point into `node_modules` and are
   created per machine, like `.git/hooks`. Add them to `.gitignore`:

   ```gitignore
   .claude/hooks/guard_protected_commit.sh
   .claude/hooks/guard_branch_scoped_git.sh
   .claude/hooks/guard_merge_confirmation.sh
   ```

5. **Commit the layer 2 registration.** With `jq` available, `setup.sh`
   adds the hooks of `claude-hooks/settings.json` to `.claude/settings.json`,
   keeps everything else in that file and never adds a hook twice. Commit
   `.claude/settings.json`, so every clone, a collaborator's included,
   registers the same hooks; each clone still runs `setup.sh` for the
   symlinks, and until it does Claude Code reports the hook scripts as
   missing. Without `jq`, register them by hand from that reference file. Until
   they are registered, Claude Code agents only meet layer 1, and nothing asks
   before `git stash`, `checkout` or `reset`.

6. **Wire CI.** Call the shared workflows with the repo's dependencies so they
   resolve the shared config, pinning this repo's release tag:

   ```yaml
   jobs:
     commitlint:
       uses: lumina-w/engineering-standards/.github/workflows/shared-commitlint.yml@v1.0.0
       with:
         install-dependencies: true
   ```

   `shared-pr-title.yml` takes the same `install-dependencies` input.

### Repos without a root `package.json` (devcontainer install)

Owner decision of 2026-12-06: a repository with no root `package.json`
(Python, or code under `backend/`) does not add one just for the hooks. Its
dev container installs them:

1. Copy `templates/devcontainer/install-standards.sh` to
   `.devcontainer/install-standards.sh` and set `STANDARDS_REF` to the release
   the repo uses.
2. In `.devcontainer/devcontainer.json`:
   `"postCreateCommand": "bash .devcontainer/install-standards.sh"`.
3. Add `.lumina/` and the three `.claude/hooks/guard_*.sh` symlinks of step 4
   to `.gitignore`, and commit `.claude/settings.json` (step 5).

The script clones the pinned tag into `.lumina/engineering-standards`, inside
the repository, and runs its `setup.sh --claude`, so the hook symlinks are
relative and work both in the container and on the host. The `dev` image needs
`git` and `bash`, and `jq` for the layer 2 registration. A developer without
the dev container runs the same script by hand once per clone. The upgrade PR
of each release moves `STANDARDS_REF` to the new tag.

### Updating a repo to a newer version

```sh
npm install --save-dev github:lumina-w/engineering-standards#vX.Y.Z
bash node_modules/@lumina-w/dev-standards/setup.sh
```

The first line moves `package.json` and the lockfile to that release; commit
both in a PR. `setup.sh` picks up new or renamed hooks.

## Shared CLAUDE.md text

`docs/claude-git-flow.md` is the canonical copy of the "Shared git flow"
section that used to be duplicated by hand, word for word, in the `CLAUDE.md`
of every product repo (the branch flow, commit and PR conventions, and the
rules Claude follows when it commits and pushes). It is not the machine-
readable policy (that is `rules/flow.json`); it is the prose a person or an
agent reads.

It is not an npm-installed file: most product repos do not have this package
installed (see Adoption status below), and this text has nothing to do with
commitlint or the git hooks. A consumer instead:

1. Copies `docs/claude-git-flow.md` into its own repo as
   `.claude/shared-git-flow.md`, committed.
2. In its `CLAUDE.md`, replaces the section's body with a single line,
   between markers that mark where a resync goes:

   ```markdown
   ### Shared git flow

   <!-- shared-git-flow:start -->

   @.claude/shared-git-flow.md

   <!-- shared-git-flow:end -->
   ```

When this file changes, recopy it into every consumer repo listed in its first line in the same task, or not
at all, same rule as when the section was duplicated inline. There is no
automated resync yet; the markers exist so one can be added later without
changing every consumer's `CLAUDE.md` again.

## Relationship with `lumina-w/agents`

- **This repo defines the rules and enforces them in CI.** Commit format,
  scopes and the branch chain are decided here, and since 2026-12-05 the
  workflows that check them (`shared-commitlint.yml`, `shared-pr-title.yml`,
  `shared-validate-pr-base.yml`, `repo-sync.yml` and the rest of
  [Shared workflows](docs/shared-workflows.md)) live here too.
- **`lumina-w/agents` keeps only the AI agents:** the dev agent, the QA agent,
  the Claude code review and the docs sync. Its `v4` tag stays frozen at
  `v4.21.0`, the last release that contains the moved workflows, so a
  caller still pointing there keeps working, with no fix from here, until
  its repository adopts this one.
- **How CI gets the rules.** The shared commitlint workflows read the
  consumer repo's own `.commitlintrc.json`. With `install-dependencies: true`
  they first run `npm ci` in the consumer repo (no key: the repo is public),
  so that a config extending
  `@lumina-w/dev-standards/commitlint` resolves. With `dev-standards-ref: vX.Y.Z` they clone this repo at that tag
  into a scratch install instead, over anonymous HTTPS (no key), so the consumer needs only the one-line
  `.commitlintrc.json`; prefer it for a new consumer.

## Replaced global hooks

The global Claude Code hooks in `wavival-coding-config` (`claude/hooks/`, linked to `~/.claude/hooks/`) were retired, and this package replaces them, installed in each repo:

- `guard_protected_commit.sh` and `guard_merge_confirmation.sh`: removed from `wavival-coding-config`, along with their `PreToolUse` registration in `claude/settings.json`. Their branch rules are now layer 1 (`hooks/`), and the adapters with the same names apply them to Claude Code.
- `guard_branch_scoped_git.sh`: its working tree rules were rebuilt in `claude-hooks/guard_branch_scoped_git.sh`. Its old push and merge rules were not carried over; layer 1 applies the `dev -> stg -> main` chain instead. The global copy stays in `wavival-coding-config` and, since 2026-12-05, runs in every repo, including the ones with this package, to enforce the owner's merge policy: no PR into `main` except from `stg`, and only the owner merges into `stg` and `main` of a flow repo.

## Documentation

- [Engineering Standard](docs/engineering-standard/README.md) and the
  standards under it.
- [Agent standard](docs/agent-standard.md), [shared git
  flow](docs/claude-git-flow.md) and [release standard](docs/release-standard.md).
- [Shared workflows](docs/shared-workflows.md), [runner
  standard](docs/runner-standard.md) and [adoption
  checklist](docs/adoption-checklist.md).
- [Roadmap](docs/roadmap.md) and [CHANGELOG.md](CHANGELOG.md).
- Collaborator page on the documentation site: not published yet (see
  [the roadmap](docs/roadmap.md#collaborator-pages-on-the-documentation-site)).

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Security

Report vulnerabilities as [`SECURITY.md`](SECURITY.md) says, never in a public
issue.

## License

MIT, see [`LICENSE`](LICENSE).
