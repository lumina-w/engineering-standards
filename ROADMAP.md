# Roadmap

Pending work for this repo.

## Next

### Adopt the security testing standard in every repository

`docs/engineering-standard/security-testing-standard.md` (0.32.0) defines
SAST and DAST by repository type. Adopt it per repository against
`docs/adoption-checklist.md`, with the other standards.

- Owner, before any DAST run: create the organization secret
  `DAST_BYPASS_HEADER` and a WAF custom rule in each Cloudflare zone
  (`terracoreapp.co`, `okroot.co`, `mikairo.co`, `luminaw.co`) that skips
  rate limiting and Bot Fight Mode for `X-Lumina-Security-Scan` with that
  value.
- SAST gaps on 2026-12-06 (from each backend's `dev`): okroot-back runs only
  gitleaks; mikairo-back has no CodeQL; no repo schedules a weekly run of every
  SAST check.
- DAST: no repository runs it. Apps with staging (TerraCore, OKroot) get both
  scans against staging; Mi Kairo and Lúmina OS have no staging, so only the
  passive scan against production until they do.
- Authenticated DAST (scanning behind the login) is not covered yet.

### Finish the standard before any more per-repo adoption

Owner decision (2026-12-06): no more per-repo migrations until the standards
work is finished and can be implemented repo by repo against one checklist.
The open adoption PRs (terracore-page #190, terracore-front #290,
mikairo-page #37) and the pushed `docs/recopy-git-flow-v0-19-4` branches
(blog-w, luminaw-page, luminaw-os-back, luminaw-os-front, okroot-back,
okroot-front, okroot-page, terracore-docs) stay parked until then.

Adoption audit of 2026-12-06 (about 16:45 UTC, from each repo's `dev`, or
`main` for main-only repos; engineering-standards at 0.21.0, agent standard
text of v0.19.4). Columns: agent standard copy byte-identical; `AGENTS.md`
points to it; `CLAUDE.md` imports (A `@.agents/agent-standard.md`,
M `@AGENTS.md`, G `@.claude/shared-git-flow.md`); version in the
`.claude/shared-git-flow.md` header (`nover`: old copy without header);
layer 1 (`@lumina-w/dev-standards` in `package.json`); layer 2 (claude-hooks
in `.claude/settings.json`); workflow files still calling
`lumina-w/agents/...@v4`; Dockerfile, compose and devcontainer.

| Repo | Agent std | AGENTS ptr | Imports | Git flow | L1 | L2 | `@v4` | Container |
|---|---|---|---|---|---|---|---|---|
| blog-w | yes | yes | A G | v0.18.1 | no | no | 0 | no/no/no |
| luminaw-page | yes | yes | A G | v0.18.1 | no | no | 0 | no/no/no |
| luminaw-os-back | yes | yes | A G | v0.18.1 | no | no | 0 | yes/deploy only/no |
| luminaw-os-front | yes | yes | A G | v0.18.1 | no | no | 0 | no/no/no |
| luminaw-docs | yes | yes | A M | missing | no | no | 0 | no/no/no |
| okroot-back | yes | yes | A G | v0.18.1 | no | no | 0 | yes/yes/yes |
| okroot-front | yes | yes | A G | v0.18.1 | no | no | 0 | yes/no/no |
| okroot-page | yes | yes | A G | v0.18.1 | no | no | 0 | no/no/no |
| okroot-docs | yes | yes | A M | missing | no | no | 0 | no/no/no |
| terracore-docs | yes | yes | A G | v0.18.1 | no | no | 0 | no/no/no |
| terracore-page | no (#190) | no `AGENTS.md` | G | nover | no | no | 0 | no/no/no |
| terracore-front | no (#290) | no `AGENTS.md` | G | nover | no | no | 0 | yes/no/no |
| mikairo-page | no (#37) | no pointer | G | nover | no | no | 0 | no/no/no |
| terracore-back | no | no `AGENTS.md` | G | nover | yes | no | 11 | in `backend/`, no devcontainer |
| mikairo-back | no | no pointer | G | v0.6.2 | no | no | 11 | in `backend/`, no devcontainer |
| mikairo-front | no | no pointer | G | v0.6.2 | no | no | 11 | yes/yes/no |
| mikairo-docs | no | no pointer | G | nover | no | no | 7 | no/no/no |
| agents, wavival-coding-config, w-ui, mikairo-ui, `.github` | n/a | none (agents: no pointer) | none | none | no | no | 0 | no |

Every flow repo has `automerge-dev.yml` and `validate-pr-base.yml`. Of the
main-only repos, w-ui, mikairo-ui and `.github` have no `automerge.yml`.

What the audit shows:

1. No repo is fully on the standard. The 10 "adopted" repos carry only the
   prose layer (agent standard and git flow text); none has layer 1 or
   layer 2, and only okroot-back meets the container standard.
2. Git flow copies drift: the 8 repos on v0.18.1 miss the v0.19.x
   stg/main merge-by-any-path paragraph; terracore-back/front/page and
   mikairo-docs/page have header-less copies, mikairo-back/front are on
   v0.6.2, and luminaw-docs and okroot-docs have none.
3. Layer 1 is only in terracore-back; layer 2 is in no repo.
4. Most repos cannot develop in a container, which the agent standard asks
   agents to do: only okroot-back has a devcontainer.

Decisions taken by the owner on 2026-12-06:

- **Layer 1 without a root `package.json`** (Python, `backend/` subfolder):
  the dev container installs it with
  `templates/devcontainer/install-standards.sh` from its `postCreateCommand`
  (README, "Repos without a root `package.json`"). Layer 2 comes with it
  (`setup.sh --claude`).
- **Docs repos** carry the git flow copy and the same imports as every flow
  repo (`@AGENTS.md`, `@.claude/shared-git-flow.md`).
- **Main-only repos** carry the agent standard and `AGENTS.md` (`CLAUDE.md`
  imports only `@AGENTS.md`), and w-ui, mikairo-ui and `.github` get
  `automerge.yml` like the rest.

Left before rollout reopens: close the per-repo "definition of adopted"
checklist ([Adoption checklist](docs/adoption-checklist.md)), then one
adoption PR per repo against it.

### Finish moving the callers off `lumina-w/agents`

The shared CI/CD and flow workflows, `repo-sync.yml` and the `start-postgres`
action moved here from `lumina-w/agents` on 2026-12-05
([Shared workflows](docs/shared-workflows.md)). Status on 2026-12-05, read
from each repo's `dev` (or `main` for main-only repos):

- Migrated, on `v0.18.1` or later: terracore-docs, okroot-back,
  okroot-front, okroot-page, okroot-docs, blog-w, luminaw-page, luminaw-docs,
  luminaw-os-back, luminaw-os-front, agents, `.github`,
  wavival-coding-config, w-ui. terracore-page and mikairo-ui call this repo
  too, still on `v0.14.0`, with open upgrade PRs. terracore-front migrated
  to `v0.14.0` in terracore-front#283 and gets later releases through
  propagation.
- Migration PR open: mikairo-page#34.
- Still on `lumina-w/agents/...@v4`: terracore-back (waits for
  terracore-back#322, which rewrites the same workflows), mikairo-back
  (waits for mikairo-back#57), mikairo-front and mikairo-docs (wait for
  their merge-policy PRs, mikairo-front#44 and mikairo-docs#45, which change
  the same `pr-title.yml` lines). Release propagation skips a repo until it
  calls this one, so each repo needs this one manual PR and nothing after it.

Each migration PR pins `v0.14.0`, the last release whose workflows behave
like `agents@v4.21.0` (same inputs, secrets and job names, so the required
check names do not change; `v0.15.0` makes Trivy block the Docker publish),
moves the AI agent callers to `agents@v5`, and rewrites the docs and caller
comments that named `lumina-w/agents` as the source. The repos migrated
first got that docs pass in separate PRs (terracore-page#184,
terracore-docs#60, okroot-back#106, okroot-front#105, okroot-page#70,
blog-w#109).

When no caller in the organization references the moved files, record it
here and in `lumina-w/agents`' README; the `v4` tag of `agents` then stays as
history. Until then, an urgent fix to one of these workflows also needs a
`v4.21.Z` release of `agents`, cut from `v4.21.0`.

### Adopt the container dependencies standard in every repository

[Container dependencies standard](docs/engineering-standard/container-dependencies-standard.md),
one PR per repository against `dev`. Status on 2026-12-05 at 20:00 UTC.

**Phase 1**, against the first text of the standard (hashed pip-tools
lockfiles, digest-pinned bases, BuildKit layer cache, CI inside the `dev`
image):

- Merged: mikairo-back #58, okroot-back #97, luminaw-os-back #66,
  terracore-front #282.
- Open, auto-merge armed: terracore-back #322 (`test-image-target: dev`,
  `timeout-minutes-test: 35`: the suite takes about 23 minutes in the image
  against the PostgreSQL service container, 14 on the runner's own
  PostgreSQL), okroot-front #100 (digest-pinned bases, pnpm store cache
  mount, CD build cache), mikairo-front #45 (digest-pinned bases, anonymous
  `node_modules` volume instead of the named one, a PR job that builds the
  runtime image).

**Phase 2**, against the text amended the same day (`uv` and `uv.lock`,
Renovate, hardened non-root runtime with a `HEALTHCHECK`, `.dockerignore`,
Trivy on `HIGH`, `.python-version`/`.nvmrc` as build arguments, Compose and a
dev container, Dockerfiles for the Vercel sites). Order: okroot-back (pilot),
terracore-back, luminaw-os-back, mikairo-back, the four frontends, then the
nine page and documentation sites.

- okroot-back: in progress on `chore/adopt-uv-and-hardened-image`, not pushed
  yet. Done and checked with Docker: `pyproject.toml` plus `uv.lock` with the
  same versions the pip-tools lockfiles pinned, the four stages on `uv sync
  --frozen`, a runtime as UID 10001 over root-owned files with a
  `HEALTHCHECK`, `.python-version`, `renovate.json`, `.dockerignore`,
  `compose.yml` (`okroot-api`, port 8002, PostgreSQL 16 on 55420,
  `okroot-net`), `.devcontainer/`, a Makefile that runs everything in the
  container. Lint and the 581 tests pass in the `dev` image against
  PostgreSQL. Left: the `PYTHON_VERSION` build argument in CI and CD, the CI
  tests on a PostgreSQL service instead of SQLite, Trivy on `HIGH`, the docs
  that still describe pip.

Findings to reuse in the other repositories:

- Compose cannot read `.python-version`. The Makefile exports
  `PYTHON_VERSION` from it, Compose fails with a message when it is unset,
  and the dev container writes `.devcontainer/.env` in `initializeCommand`
  and includes the root `compose.yml` with that env file.
- Renovate cannot update a base image digest whose tag is a build argument.
  A regex custom manager names the tag, and the `deps` stage fails the build
  when the pinned image's Python differs from `.python-version`.
- An `.env.example` that sets `COMPOSE_PROJECT_NAME` for the VPS stacks
  overrides the Compose `name:` once it is copied to `.env.local` and passed
  with `--env-file`: pass `--project-name` explicitly.
- A pre-push hook that runs a long suite outlives the SSH connection to
  GitHub ("Connection to github.com closed by remote host"): push over HTTPS,
  which connects after the hook.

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
2. **Only `.github/workflows` is upgraded.** Package consumers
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

### Align every runner with the runner standard

Owner goal of 2026-12-05: every runner of the organization follows
[the runner standard](docs/runner-standard.md); the runners are fixed to match
it, never the standard to match the hosts. State on 2026-12-05:

- Done: the extra build listeners (`*-2`, `lumina-w`, `terracore-front`) were
  removed from the build host, so each product with a private repo has one
  (`jit-mikairo`, `jit-terracore`) and the `Default` and `lumina-w-build`
  groups are empty. The four deploy runners (`okroot-vps`, `terracore-vps`,
  `lumina-os-vps`, `mikairo-vps`) are online with their `<product>-vps`
  label only, and every deploy group has its workflow allowlist. Mi Kairo has
  its two image slots (`image-runner-mikairo-1` and `-2`, 2 GB and 1 CPU each)
  with the listener of 0.17.3.
- Install 0.20.0 on the build host (its changelog's `### Build host`): the
  image runners stop exposing the JIT config in `ps` (0.19.5) and their image
  starts rebuilding weekly. Restarting the slots kills the jobs they are
  running: do it while they are idle.
- Install the light slots of 0.23.0 (`runners/build-runner/install.sh`,
  4 slots per product): they replace the single-slot
  `gha-listener-<product>.service`, whose script lives only on the host and
  still passes `--jitconfig` on the command line, and they remove the
  4 to 20 minute queues measured on mikairo-back. Then reinstall the image
  runners with their per-slot cache.
- Create the `web-build` group and its `web` pool (`--no-cache`, 3 or 4
  slots of 1 CPU and 2 GB) for `mikairo-page`, `mikairo-docs`, `mikairo-ui`
  and `terracore-page`, and point their workflows at it.
- Point the light jobs of every private repo at its build runner
  (`runner-label` of the single-job workflows, `light-runner-label` of the CI
  gates) once its slots are online. Held by the per-repo adoption freeze.
- TerraCore image runners: `terracore-page` is private, so it needs two
  `image-runner-terracore-<slot>` units.
- `okroot-vps` runs from `/home/okroot-runner/actions-runner` and
  `terracore-vps` as user `gh-runner`: re-register both with
  `register-deploy-runner.sh --reconfigure` (the owner, who holds the
  registration token) so they use `<product>-runner` and
  `/opt/actions-runner/<product>-deploy`.
- Capacity: the build host has 2 vCPU and 7.7 GB, shared with n8n and
  cloudflared, with CPU pressure above 50% on 2026-12-06. It can carry the
  light slots only; the heavy slots of two products need the recommended
  8 vCPU and 32 GB host of the runner standard ("Capacity").

### Make engineering-standards private

The owner plans to make this repo private again. Today every consumer reads it
anonymously, so the switch breaks them unless these are ready first.

**Blocker: public consumers.** GitHub does not let a public repository call a
reusable workflow stored in a private one, and every consumer has been public
since 2026-12-04 (`uses: lumina-w/engineering-standards/.github/workflows/...`).
This repo can only go private after, or together with, every consumer; private
consumers spend paid Actions minutes, so their jobs need the self-hosted
runners first.

**Decision (owner, 2026-12-06): this repo stays public for now.** Making it
private is postponed, not dropped: nothing below is to be done yet. It holds
rules and workflows, no secrets (secrets live in GitHub settings, never in
the code), so being public exposes nothing sensitive. Revisit only together
with making every consumer private, and then work through this list in order.

1. **A read-only App.** A GitHub App with `contents: read` only, installed on
   this repository only (suggested name `lumina-w-standards-read`). The
   organization gets the variable `STANDARDS_READ_APP_CLIENT_ID` and the
   secret `STANDARDS_READ_APP_PRIVATE_KEY`, visible to every repo. A leaked
   key can only read this repository. Done 2026-12-06: the owner created
   `lumina-w-standards-read`, installed on this repository only, with the
   organization secret and variable (all repositories). Unused until a
   caller passes the secret; since 0.29.1 a caller that does not is
   unaffected.
2. **Callers pass the secret** (0.28.0 Adoption) to `shared-commitlint.yml`,
   `shared-pr-title.yml` and `shared-validate-pr-base.yml`, replacing
   `DEV_STANDARDS_DEPLOY_KEY` in their `secrets:`. Owner decision
   (2026-12-06): no separate PR per repo; it goes into each repo's migration
   when the per-repo rollout freeze lifts.
3. **Reusable workflows reachable.** Settings, Actions, General, Access:
   "Accessible from repositories in the lumina-w organization". Without it no
   repo can call `shared-*.yml`, `automerge-*.yml` or the promotion.
4. **Renovate presets.** `renovate.json` in luminaw-os-back, luminaw-os-front,
   mikairo-ui, okroot-back and w-ui extends
   `github>lumina-w/engineering-standards//configs/renovate/default.json`;
   the Renovate App needs access to this repo.
5. **wavival-coding-config.** Its `ci.yml` ("Global instructions match
   engineering-standards") and `sync-instructions.yml` download
   `docs/claude-instructions.md` from `raw.githubusercontent.com` without a
   token; they need the App token (`sync-instructions.yml` already mints
   one for its PR).
6. **pnpm and Docker installs.** luminaw-os-front (and any pnpm consumer)
   depends on `"@lumina-w/dev-standards": "github:lumina-w/engineering-standards#<tag>"`,
   which pnpm downloads as a public codeload tarball, in CI and in the
   Docker build's dependency stage, with no credential; luminaw-os-back's
   local install does the same. The `insteadOf` rewrite does not cover a
   tarball download: these need an authenticated registry or tarball URL
   (CI token, a Docker build secret) or to drop the dependency.
7. **Agents and developer machines.** The `luminaw-agents` App is installed
   on all repositories, so agent sessions keep reading it; any other machine
   needs its own access.
8. **Then** delete the deploy key `dev-standards-ci-read-access` and switch
   the visibility.

### Keep every merge with the owner and the auto-merge workflows

Owner decisions: only the owner merges into `stg` and `main` of a flow repo,
by hand in the browser (2026-12-05; the `dev -> stg` promotion workflow is the
one automatic exception), and AI agents never merge or arm auto-merge into any
branch, the default branch included: they open PRs, and the auto-merge
workflows merge them once the required checks pass (2026-12-06). On
2026-12-05 luminaw-page #47, blog-w #104 and luminaw-os-front #41
(`stg -> main`) had been merged with the owner's account without the owner.

Done:

- 0.19.0: `shared-validate-pr-base.yml` fails while auto-merge is armed on a
  PR into `stg` or `main`; `shared-promote-dev-to-stg.yml` refuses any pair
  but `dev -> stg`. wavival-coding-config #9: the global Claude Code guard
  catches `gh pr merge`, `gh api .../pulls/N/merge` and the GraphQL merges.
- 0.22.0: `stg` and `main` of every flow repo admit pushes and merges only
  from the owner (`push_allowlist`, applied by repo-sync as the protection's
  `restrictions`).
- 2026-12-06, outside this repo: AI agents act as the `luminaw-agents` GitHub
  App (installed on lumina-w, no admin, its own API quota). On the owner's
  machine Claude Code gets it through `GH_CONFIG_DIR` and `GIT_CONFIG_*` in
  `~/.claude/settings.json`, with a 1 hour installation token refreshed every
  20 minutes by a systemd user timer; the owner's `gh` login and GitHub SSH
  key were removed from that machine and from GitHub. The owner merges and
  administers the organization in the browser.
- 0.25.0: `dev` and main-only `main` admit only the owner's token (used by
  the auto-merge workflows) and the `lumina-w-release` App; no allowlist
  admits `luminaw-agents`. `automerge-main.yml` fails instead of falling back
  to the workflow token, which `main` would refuse. The global instructions
  no longer let agents merge in main-only repos.

Still open, in order:

1. **An App for auto-merge and promotion.** `PROMOTE_TOKEN` is the owner's
   token and every workflow on `dev` can read it, so a workflow an agent
   lands on `dev` could merge into `main` with it. Since 0.30.0 the auto-merge
   and promotion workflows mint a repo-scoped `lumina-w-automerge` App token
   (created by the owner on 2026-12-06), admitted on `dev`, `stg` and
   main-only `main`, never on `main` of a flow repo. Left: every caller passes
   `AUTOMERGE_APP_PRIVATE_KEY` (0.30.0 adoption issue), then `PROMOTE_TOKEN`
   leaves these callers and the organization secret is deleted.
2. **Owner review on workflow changes.** Since 0.29.0 repo-sync requires code
   owner review on `dev` and main-only `main` wherever `.github/CODEOWNERS`
   (from `templates/codeowners/CODEOWNERS`) covers `.github/workflows/`, with
   `lumina-w-release` as the only bypass app for its upgrade PRs (owner
   decision of 2026-12-06: no review on propagation and promotion PRs). Left:
   each repo adopts the CODEOWNERS file (0.29.0 adoption issue), and the first
   apply confirms that code owner review holds with 0 required approvals.
3. **repo-sync on its App.** Since 0.26.0 repo-sync mints its token from the
   `lumina-w-repo-sync` App and falls back to `BRANCH_PROTECTION_TOKEN` only
   while the App credentials are missing. Left: the owner adds the
   `REPO_SYNC_APP_CLIENT_ID` variable and the `REPO_SYNC_APP_PRIVATE_KEY`
   secret, then a later release drops the fallback and the secret.
4. **Renovate.** Its config arms platform auto-merge for patch and minor
   updates, which merges as `renovate[bot]`. When Renovate is installed, add
   its App to `dev`'s allowlist (and main-only `main`), or let the auto-merge
   workflows arm its PRs.
5. **Callers.** While migrating each caller (above), add
   `auto_merge_enabled` to the `validate-pr-base.yml` types, so the check
   fails the moment auto-merge is armed on a PR into `stg` or `main`.
6. **The global guard.** wavival-coding-config's
   `guard_branch_scoped_git.sh` still lets an agent merge in main-only repos
   and into `dev`; make it deny every agent merge and `--auto`. Its
   `claude/settings.json` copy also lacks the `luminaw-agents` env block.
7. **Find who merged the three PRs** of 2026-12-05 (the Claude Desktop
   session and any GitHub MCP server were never checked).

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
