# Contributing to Engineering Standards

The existing repository slug and package name, `dev-standards` and
`@lumina-w/engineering-standards`, remain compatibility identifiers for consumers.

This package decides the git rules of every product repo that installs it, so
a change here is a change to how those repos commit, push and merge. Read the
README first, in particular the architecture and the adoption status.

## Contents

<!-- toc -->
- [Workflow](#workflow)
- [Branches and commits](#branches-and-commits)
  - [Branch names](#branch-names)
  - [Commit messages](#commit-messages)
- [Where each rule lives](#where-each-rule-lives)
- [Verifying a change](#verifying-a-change)
- [Releasing](#releasing)
- [Access](#access)
<!-- tocstop -->

## Workflow

1. Branch from `main`, named as in [Branches and commits](#branches-and-commits).
2. Make the change and verify it (see below).
3. Commit in the format of [Branches and commits](#branches-and-commits).
   `config` is the usual scope for rule changes, `docs` for documentation.
4. Open a PR against `main`. Do not push to `main` directly.
5. After the merge, consumers do not change until their lockfile moves (see
   [Releasing](#releasing)).

Everything in the repo is in English: code, comments, messages printed by the
hooks, docs and PR text.

## Branches and commits

The values below come from `rules/flow.json` (`branch_naming`) and
`rules/commit-format.env` in this repository, which the hooks
and CI enforce. A test there keeps this table identical to them.

### Branch names

Format: `<type>/<short-kebab-case-description>`, or
`<type>/<TICKET-123>-<description>` with a ticket.

| Type | Use it for |
|---|---|
| `feature` | A new capability (`feat` is accepted too) |
| `fix` | A bug fix |
| `chore` | Maintenance with no behaviour change |
| `refactor` | Restructuring code without changing behaviour |
| `docs` | Documentation only |
| `test` | Tests only |
| `security` | A security fix or hardening |

- One task, one branch, one pull request.
- Never a `claude/` prefix or any tool's auto-generated name.
- Exempt: `renovate/*` and `dependabot/*`, opened by bots.

### Commit messages

Format: `<type>(<scope>): <imperative description>`

| Rule | Value |
|---|---|
| Scope | Mandatory, from the list below |
| Header length | 72 characters at most (a trailing ` (#<number>)` does not count) |
| Description | Imperative, lowercase after `: `, no trailing period, no em dash |
| Body | Optional: why the change exists, not what the diff does |
| Breaking change | `!` after the scope and a `BREAKING CHANGE:` footer |

| Type | Use it for |
|---|---|
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation only |
| `style` | Formatting with no logic change |
| `refactor` | Code change that neither fixes nor adds |
| `perf` | A performance improvement |
| `test` | Adding or fixing tests |
| `build` | Build system, packaging or dependency tooling |
| `ci` | CI configuration and workflows |
| `chore` | Maintenance that fits no other type |
| `revert` | Reverting an earlier commit |

| Scope | Area |
|---|---|
| `api` | API endpoints and contracts |
| `ui` | User interface |
| `db` | Database, models and migrations |
| `auth` | Authentication and authorization |
| `ci` | CI pipelines |
| `deploy` | Deployment and infrastructure |
| `docs` | Documentation |
| `config` | Configuration and rules |
| `tests` | Test suites and fixtures |
| `security` | Security controls |
| `deps` | Dependencies |
| `core` | Core domain logic |
| `seo` | Search engine optimization |
| `a11y` | Accessibility |
| `billing` | Billing and payments |
| `release` | Versions and releases |

Examples: `feat(auth): add password reset endpoint`,
`fix(ui): keep the toast above open dialogs`.

The pull request title uses the same format; it becomes the merge commit's
message.

## Where each rule lives

| Rule | Files to change |
|---|---|
| Commit types, scopes and header length | `rules/commit-format.env`. `commitlint/index.js` and `hooks/guard_commit_format.sh` both read it; changing it is enough for both. |
| The ` (#<number>)` suffix a squash merge ignores, and the header shape itself (case, period, em dash) | `commitlint/index.js` (`PR_SUFFIX`) **and** `hooks/guard_commit_format.sh` (the `sed` pattern and the shape checks). Not derived from `rules/commit-format.env`: a regex is not portable between a POSIX bash pattern and a JS one. They must stay identical by inspection. |
| Protected branches for commits | `hooks/guard_protected_commit.sh` |
| Push chain (`dev -> stg -> main`) | `hooks/guard_push_chain.sh` |
| Merge confirmation | `hooks/guard_merge_confirmation.sh` |
| Working tree rules for agents (stash, checkout, reset, worktrees) | `claude-hooks/guard_branch_scoped_git.sh` |
| How an agent's command is parsed | `claude-hooks/lib/common.sh`, `claude-hooks/lib/tokenize.jq` |
| Installation per hook manager | `setup.sh`, `husky-templates/` |
| Branch protection, required checks and repo settings that `repo-sync.yml` applies | `rules/flow.json` |
| Release and versioning standard of the product repos (automatic version computation, tag format, generated changelog, workflow checks) | `docs/release-standard.md`, and the release workflow in `.github/workflows/` when a rule or check changes. |

Principles to keep:

- Branch rules live only in layer 1 (`hooks/`). Layer 2 (`claude-hooks/`)
  calls layer 1 and translates the exit code; its only rules of its own are
  the working tree ones.
- The adapters never emit `allow`. `deny` wins over `ask`.
- A command that sets `LUMINA_MERGE_CONFIRMED=1` by itself is always `ask`:
  an agent cannot confirm its own merge.
- `setup.sh` stays idempotent and never replaces a hook it did not create.
- Every script still runs standalone (`exit 0` allows, `exit 1` blocks).

When a rule changes, update the README in the same PR. A new scope or type
also changes what the product repos without the package accept only after
they adopt it, since their `.commitlintrc.json` is a copy.

## Verifying a change

The repository CI checks shell syntax and the automated regression tests.
Reusable workflows and opt-in configurations also require validation against
a representative consumer before release.
Run these checks locally and list their results in the PR's test plan. The
tests do not replace the consumer installation and other checks below.

```sh
python3 -m unittest discover -s tests -v
npm ci --ignore-scripts
node --test tests/commitlint.test.cjs

# Syntax of every script.
for f in hooks/*.sh claude-hooks/*.sh claude-hooks/lib/common.sh setup.sh; do bash -n "$f"; done
shellcheck hooks/*.sh claude-hooks/*.sh claude-hooks/lib/common.sh setup.sh   # if installed

# rules/ data files parse, and both consumers of commit-format.env agree.
python3 -c "import json; json.load(open('rules/flow.json'))"
node -e "const c = require('./commitlint/index.js'); console.log(c.rules['type-enum'], c.rules['scope-enum'])"

# Commit format, standalone.
printf 'docs(docs): valid message\n' >/tmp/msg && bash hooks/guard_commit_format.sh /tmp/msg
printf 'feature: invalid\n' >/tmp/msg && bash hooks/guard_commit_format.sh /tmp/msg   # must exit 1
```

Install into a throwaway consumer repo to test layers 1 and 2 end to end:

```sh
tmp="$(mktemp -d)" && cd "$tmp"
git init -q -b dev consumer && cd consumer
git commit -q --allow-empty -m "chore(config): init" --no-verify
mkdir -p node_modules/@lumina-w
cp -r /path/to/dev-standards node_modules/@lumina-w/dev-standards
bash node_modules/@lumina-w/dev-standards/setup.sh --claude
bash node_modules/@lumina-w/dev-standards/setup.sh --claude   # second run: nothing new

git commit --allow-empty -m "chore(config): x"                 # blocked on dev
git switch -c feature/x
git commit --allow-empty -m "feature: bad"                      # blocked by commit-msg
git commit --allow-empty -m "docs(docs): good"                  # allowed

# Layer 2: feed an adapter the JSON Claude Code sends.
printf '{"tool_input":{"command":"git stash"},"cwd":"%s"}' "$PWD" \
  | bash .claude/hooks/guard_branch_scoped_git.sh              # ask
```

For a change to `setup.sh`, repeat the install with `--manager=lefthook`
(a repo with `lefthook.yml`) and `--manager=husky` (a repo with `.husky/`)
when the change touches those paths.

## Releasing

This repository releases itself. When `Standards verification` passes on a
push to `main` and `package.json` carries a version with no tag yet,
`release.yml` tags that commit `vX.Y.Z`, creates the GitHub release and
dispatches `repo-sync.yml` from the new tag with `dry_run: false`, so the
released `rules/flow.json` and `rules/main-only.json` reach every managed
repo. Since 0.30.1 it only dispatches repo-sync when the release changes
`rules/flow.json`, `rules/main-only.json`, `.github/repo-sync.config.yml` or
`repo-sync.yml` since the previous tag, so docs-only releases do not spend the
repo-sync App's hourly API quota; a manual dispatch of `release.yml` always
applies. Then it dispatches `propagate-release.yml`, which opens the upgrade PR in
every repo that calls these workflows and, when the release asks for it, the
adoption issue for the dev agent ([Shared
workflows](docs/shared-workflows.md#release-propagation-propagate-releaseyml)).
A merge that does not bump the version releases nothing. The
[release standard](docs/release-standard.md#main-only-repositories) still
plans to compute the version from the PR titles; until then the version is
bumped by hand in the PR.

Each release is an immutable git tag `vX.Y.Z` on a merge commit of `main`,
with the same version in `package.json` and `package-lock.json`. The private package is consumed from immutable Git tags, not an npm registry.
The first tag is `v0.2.0`; `0.1.0` was never tagged.

| Kind of change | Examples | Version |
|---|---|---|
| Fix that accepts and rejects the same messages and pushes | A bug in a hook, a message wording, docs that ship in the package | patch (`0.2.0` -> `0.2.1`) |
| Rule or feature that only accepts more | A new scope or type, a relaxed length check, a new option in `setup.sh` | minor (`0.2.0` -> `0.3.0`) |
| Rule that rejects something that used to pass | A removed scope, a stricter check | minor while the version is `0.x`, major from `1.0.0`; it needs a matching PR in each consumer |

- Bump the version in the same PR as the change:
  `npm version X.Y.Z --no-git-tag-version` updates both files, and move the
  changelog's entries under a `## X.Y.Z (date)` heading.
- When a change under `runners/` (the shared `listener.sh`, `image-runner/`
  or `build-runner/`) must be installed on the build
  host, add a `### Build host` subsection to the version's changelog section
  saying so. It is not an `### Adoption` subsection: no consumer repo has
  anything to do, and the owner reinstalls as the [runner
  standard](docs/runner-standard.md#registering-a-runner) says. A release
  without it needs nothing on the host.
- When consumers must do something to use the change (set a new input, add a
  file, adopt a new workflow), add an `### Adoption` subsection to the
  version's changelog section saying what to do and which repos it applies
  to. Its text becomes the adoption issue in every consumer, so write it as
  instructions an agent can follow. A change that breaks callers says
  `BREAKING` in its entry, which keeps its upgrade PRs from merging on their
  own.
- After the merge, nothing is manual: `release.yml` validates the version
  (matching `package.json` and `package-lock.json`, ancestry, a successful CI
  run on `main`), tags, releases and applies repo-sync. If it failed, re-run
  it with `gh workflow run release.yml -f tag=vX.Y.Z`.
- Tags are never moved or deleted. To roll back, consumers install the
  previous tag.
- Package consumers (the git hooks) depend on
  `github:lumina-w/engineering-standards#vX.Y.Z`, and their
  `package-lock.json` pins the tag's commit; the propagation does not touch
  them. A release reaches a package consumer only when it runs `npm install --save-dev github:lumina-w/engineering-standards#vX.Y.Z`
  and commits both files, and then each developer re-runs `setup.sh`.
- A change that can block commits or pushes that used to pass needs a
  matching PR in each consumer, so the consumer's own commits and branches
  keep passing after the update.

## Access

The repo is public: consumers install it with no credential, and CI reads it
over anonymous HTTPS. No deploy key is needed for a new consumer. See the
README section "Access: the repo is public".
