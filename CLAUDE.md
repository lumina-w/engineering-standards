# CLAUDE.md: @lumina-w/dev-standards

Private npm package with the git conventions of the Lúmina W product repos.
`README.md` describes the rules, the architecture, how a product repo installs
it and which repos have it. `CONTRIBUTING.md` has the workflow and the
verification steps. Read both before changing a rule.

## What this repo is

- The single source of truth for the commit format, the protected branches
  and the `dev -> stg -> main` chain of the product repos.
- Local only: layer 1 native git hooks (`hooks/`), layer 2 Claude Code
  adapters (`claude-hooks/`), the commitlint config (`commitlint/index.js`)
  and the installer (`setup.sh`). Nothing here runs in CI by itself.
- Version `0.1.0`, no tags. Consumers pin a commit of `main` through their
  lockfile. Today only terracore-back has it installed (on `dev` and `stg`).

## What it is not

- Not CI. The workflows that lint commits and PR titles in CI live in
  `lumina-w/agents` (`shared-commitlint.yml`, `shared-pr-title.yml`); they read
  this package's config only when the consumer passes
  `install-dependencies: true`.
- Not the user-level Claude Code config. That is `wavival-coding-config`,
  whose global branch guard steps aside in repos that have this package.

## Rules for changes

- Everything in English: code, comments, hook messages, docs, commits, PRs.
  No em dashes anywhere.
- Commits follow this package's own rules: `<type>(<scope>): <description>`,
  scope mandatory, 72 characters max. Check a message with
  `bash hooks/guard_commit_format.sh <file>`.
- Branch from `main`, one PR per task, never push to `main`.
- Branch rules go in `hooks/` only. `claude-hooks/` calls them and translates
  the exit code; its only own rules are the working tree ones in
  `guard_branch_scoped_git.sh`. Adapters never emit `allow`; `deny` wins over
  `ask`; a command that sets `LUMINA_MERGE_CONFIRMED=1` itself is `ask`.
- The type and scope lists exist twice, in `commitlint/index.js` and in
  `hooks/guard_commit_format.sh`. Change both or neither.
- `setup.sh` must stay idempotent and must not replace hooks it did not
  create.
- Scripts target bash and must keep working standalone. Layer 2 needs `jq`.
- A rule, installer or adoption change updates `README.md` in the same PR.

## Verifying

No test suite and no CI. Before a PR, run `bash -n` on every script, the
standalone checks and the throwaway consumer install from `CONTRIBUTING.md`,
and write the commands and results in the PR's test plan.
