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
- [Who reviews what](#who-reviews-what)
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

## Who reviews what

| Change | Reviewer | How it merges |
|---|---|---|
| `.github/workflows/`, `.github/actions/`, `.github/CODEOWNERS` | The owner (`@wavival`, [CODEOWNERS](/.github/CODEOWNERS)) | After the owner approves and the checks pass, by `automerge.yml` |
| Anything else (rules, hooks, docs, templates, scripts) | The owner reads the PR; no approval is required by the branch protection | `automerge.yml` once the required checks pass |
| A breaking change (`!` in the PR title) | The owner, explicitly, because every consumer's upgrade PR waits for the owner too | Same as above |
| `chore(release)` and version commits from `lumina-w-release` | Nobody: generated by `version.yml` | With the PR they belong to |

Agents open PRs and never merge them or arm auto-merge.

## Releasing

Every merged PR is a release, published automatically. Nothing about the
version is done by hand.

| Step | Who | What happens |
|---|---|---|
| 1. Write the change | You | Changelog entries go under `## Unreleased` at the top of `CHANGELOG.md` |
| 2. Open the PR | `version.yml` | Computes the version from the PR title and the latest tag, writes it to `package.json`, `package-lock.json` and the changelog heading, and commits it to the branch as `lumina-w-release`. It runs again when the title changes or `main` moves |
| 3. Merge | `release.yml` | Tags `vX.Y.Z`, creates the GitHub release and, when the policy changed, applies repo-sync |
| 4. Propagate | `propagate-release.yml` | Opens one upgrade PR per consumer: workflow refs, the verbatim copies, the Renovate preset pinned in `renovate.json` (created when missing), `STANDARDS_REF` of the dev container and the removal of `.github/dependabot.yml`. `merge-release-upgrades.yml` merges it when green unless it is breaking. A release with `### Adoption` adds its section to the repo's single `Adopt engineering-standards` issue |
| 5. Package | Renovate | Upgrades `github:lumina-w/engineering-standards#vX.Y.Z` in `package.json` (only the two OS repos use the package) |

| PR title | Version |
|---|---|
| `<type>(<scope>)!: ...`, or a `BREAKING CHANGE:` footer line in the PR body | major (`1.9.1` -> `2.0.0`) |
| `feat(...)` | minor (`1.9.1` -> `1.10.0`) |
| Any other type (`fix`, `docs`, `ci`, `chore`, ...) | patch (`1.9.1` -> `1.9.2`) |

- One PR per part of the standards being refined. Every change of that part
  goes into it, and it merges once, when the part is done: one release and
  one round of upgrade PRs in the consumers, not one per change.
- After `version.yml` commits, pull the branch before pushing again.
- A breaking change (one that rejects what used to pass, or that callers
  must adapt to) is a major version: mark the PR title with `!`.
- Run it locally: `python3 scripts/next_version.py --title "<PR title>"`.
- Each release is an immutable git tag `vX.Y.Z` on a merge commit of `main`.
  Tags are never moved or deleted; to roll back, consumers install the
  previous tag. The package is consumed from Git tags, not an npm registry.
- If `release.yml` failed, re-run it with
  `gh workflow run release.yml -f tag=vX.Y.Z`.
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
- A change that can block commits or pushes that used to pass needs a
  matching PR in each consumer, so the consumer's own commits and branches
  keep passing after the update.

## Access

The repo is public: consumers install it with no credential, and CI reads it
over anonymous HTTPS. No deploy key is needed for a new consumer. See the
README section "Access: the repo is public".
