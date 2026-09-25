# Contributing to @lumina-w/dev-standards

This package decides the git rules of every product repo that installs it, so
a change here is a change to how those repos commit, push and merge. Read the
README first, in particular the architecture and the adoption status.

## Workflow

1. Branch from `main`: `<type>/<short-kebab-case-description>`.
2. Make the change and verify it (see below).
3. Commit with this package's own format: `<type>(<scope>): <description>`,
   scope mandatory, header of 72 characters at most, lowercase after `: `, no
   trailing period, no em dash. `config` is the usual scope for rule changes,
   `docs` for documentation.
4. Open a PR against `main`. Do not push to `main` directly.
5. After the merge, consumers do not change until their lockfile moves (see
   [Releasing](#releasing)).

Everything in the repo is in English: code, comments, messages printed by the
hooks, docs and PR text.

## Where each rule lives

| Rule | Files to change |
|---|---|
| Commit types, scopes, header length | `commitlint/index.js` **and** `hooks/guard_commit_format.sh` (`TYPES`, `SCOPES`, `MAX_HEADER`). They must stay identical. |
| Other commit message checks (case, period, em dash) | `hooks/guard_commit_format.sh` |
| Protected branches for commits | `hooks/guard_protected_commit.sh` |
| Push chain (`dev -> stg -> main`) | `hooks/guard_push_chain.sh` |
| Merge confirmation | `hooks/guard_merge_confirmation.sh` |
| Working tree rules for agents (stash, checkout, reset, worktrees) | `claude-hooks/guard_branch_scoped_git.sh` |
| How an agent's command is parsed | `claude-hooks/lib/common.sh`, `claude-hooks/lib/tokenize.jq` |
| Installation per hook manager | `setup.sh`, `husky-templates/` |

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

There is no automated test suite or CI in this repo. Run what applies and
list the commands and results in the PR's test plan.

```sh
# Syntax of every script.
for f in hooks/*.sh claude-hooks/*.sh claude-hooks/lib/common.sh setup.sh; do bash -n "$f"; done
shellcheck hooks/*.sh claude-hooks/*.sh claude-hooks/lib/common.sh setup.sh   # if installed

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

- There is no release process yet: no tags, no changelog, no registry. The
  version in `package.json` is `0.1.0` and has not been bumped.
- Consumers depend on `github:lumina-w/dev-standards#main` and their
  `package-lock.json` pins a commit. A merge here reaches a consumer only when
  that consumer runs `npm install github:lumina-w/dev-standards#main` and
  commits the lockfile, then each developer re-runs `setup.sh`.
- A change that can block commits or pushes that used to pass (a removed
  scope, a stricter check) needs a matching PR in each consumer, so the
  consumer's own commits and branches keep passing after the update.

## Access

The repo is private. CI in each consumer installs it with a read-only deploy
key (`DEV_STANDARDS_DEPLOY_KEY`), one per consumer repo. Adding a consumer
means adding its public key as a deploy key here, without write access. See
the README section "Access: the repo is private".
