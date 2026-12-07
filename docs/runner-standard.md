# Runner standard

Where the GitHub Actions jobs of the Lúmina W repos run, how a self-hosted
runner is registered, and which jobs may use it. This is the canonical text: the
`runner-label` input of the reusable workflows in this repo
([Shared workflows](shared-workflows.md)) and in `lumina-w/agents` (the AI
agents) is how a repo applies it.

Last updated: 2026-12-06.

## Contents

<!-- toc -->
- [Scope](#scope)
- [Runner kinds](#runner-kinds)
- [Registration level: organization, never repository](#registration-level-organization-never-repository)
- [Runner groups](#runner-groups)
- [Rules by kind](#rules-by-kind)
  - [Light and heavy slots](#light-and-heavy-slots)
  - [Shared `web` pool](#shared-web-pool)
  - [Deploy runner](#deploy-runner)
  - [Build runner](#build-runner)
  - [Image runner](#image-runner)
  - [Capacity](#capacity)
- [Public and private repos](#public-and-private-repos)
- [Naming](#naming)
- [Workflow side](#workflow-side)
- [Registering a runner](#registering-a-runner)
- [Adoption](#adoption)
<!-- tocstop -->

## Scope

- **Applies to** every repo listed in
  [`rules/environments.json`](/rules/environments.json) and the shared repos
  (`agents`, `engineering-standards`), that is, every repo of the `lumina-w`
  organization that runs GitHub Actions.
- **Runner slug:** the `<product>` in group names, labels and users below is
  the product's `runner_slug` in `rules/environments.json`, not its registry
  key: `lumina-os` for `os`, and `lumina-w` for both `luminaw` and `blog` (the
  corporate site, blog and docs share their runners). The others match their
  key (`terracore`, `okroot`, `mikairo`). The registry is the only place this
  mapping lives.
- **Not a runner user:** Renovate runs on Mend's infrastructure as a GitHub
  App and uses no runner; its PRs run the repo's normal CI.

## Runner kinds

| Kind | Labels | Lifetime | Used for |
|---|---|---|---|
| GitHub-hosted | `ubuntu-latest` | one VM per job | Every job, unless a rule below sends it elsewhere |
| Build runner (light) | `[self-hosted, build, <product>]` | ephemeral: one single-use runner per job, several slots per product | Light jobs of a private repo that need no Docker: commit and PR title lint, PR base check, secret scan, dependency audits, CI gates, the release workflow, docs sync |
| Image runner (heavy) | `[self-hosted, image, <product>]` | ephemeral: one single-use runner per job, with its own Docker engine | The CI of a private repo: building the `dev` image and running lint, type checks and tests inside it, `services:`, building, scanning and pushing the `runtime` image to GHCR |
| Deploy runner | `<product>-vps` only (`--no-default-labels`) | persistent | Deploy jobs that act on the VPS in place |

A job never runs on another product's runner. The one exception is the shared
`web` pool (below): the private page, docs and UI repos of every product may
share it, because each of its jobs runs in its own container with no cache
shared between jobs.

## Registration level: organization, never repository

Every self-hosted runner is registered at the `lumina-w` organization level and
belongs to its product's runner group. Repository-level runners are not
allowed.

- A runner group limits **which repos** reach the runner and, for deploy
  groups, **which workflow files on which refs**. A repository-level runner has
  no workflow allowlist, so any workflow in that repo, including one changed by
  a pull request, can reach it.
- One group serves all the repos of a product (`back`, `front`, `page`,
  `docs`), so a product needs one deploy runner, not one per repo.
- Every runner is listed in one place (organization settings, Actions,
  Runners), which makes the inventory below checkable with `gh api`.

## Runner groups

One group per product and kind:

| Group | Runners | Repository access | Public repositories | Workflow access |
|---|---|---|---|---|
| `<product>-build` | the product's build and image runners | the product's repos only | never | all workflows |
| `web-build` | the shared `web` pool | the private `*-page`, `*-docs` and `*-ui` repos of any product, listed one by one | never | all workflows |
| `<product>-deploy` | the product's deploy runner | the product's repos that deploy | only while the repo is public | the deploy workflows only, pinned to their refs (`.github/workflows/<file>.yml@refs/heads/stg` and `@refs/heads/main`). Never `dev`: it is not a hosted environment |

- The `Default` group holds no runner.
- A new workflow that needs a deploy runner is added to the group's allowlist
  in the same change that adds the workflow. Removing a workflow removes its
  allowlist entry.
- The job that runs on the deploy runner is defined in the product repo's own
  workflow file, not inside a reusable workflow, so the allowlist entry is
  that file on `stg` or `main` and does not change when a shared workflow
  moves to a new tag. It may call reusable workflows for the steps before it
  (build, scan, publish) on other runners. To verify on the first real
  deploy: that GitHub evaluates the allowlist against the caller's file for
  this shape.

## Rules by kind

### Light and heavy slots

A private repo's PR starts about ten jobs, most of them light (title, base,
commitlint, gitleaks, audits, gate) and a few heavy (building the `dev` image,
tests, type checks, the `runtime` image). With one slot per product the light
jobs, which take seconds, waited up to 20 minutes behind image builds
(measured on mikairo-back on 2026-12-06). So:

- Each product runs **light slots** (build runner, default 4 slots of
  0.5 CPU and 512 MB) and **heavy slots** (image runner, default 2 slots of
  2 CPU and 4 GB). Both are installed from `runners/` and share
  `runners/listener.sh`.
- Workflows send each job to its class: single-job light workflows take the
  build runner through `runner-label`; the CI workflows send their Docker
  jobs to `docker-runner-label` and their `gate` to `light-runner-label`
  ([Shared workflows](shared-workflows.md)).
- Light slots cost little while idle; heavy slots are what the host must be
  sized for (see Capacity).

### Shared `web` pool

The private page, docs and UI repos of every product (today `mikairo-page`,
`mikairo-docs`, `mikairo-ui` and `terracore-page`) run on one pool instead of
their product's slots: their jobs are short and rare, and a pool of 3 or 4
slots keeps them from queueing without a pair of slots per product.

- Group `web-build`, slug `web`: labels `[self-hosted, build, web]` and
  `[self-hosted, image, web]`, units `build-runner-web-<slot>` and
  `image-runner-web-<slot>`. Each job gets 1 CPU and 2 GB.
- Products stay isolated by the ephemeral container, never by the runner: the
  pool keeps **no cache** between jobs (`--no-cache`, which the installers
  require for `web`), so one product's job cannot leave anything for
  another's.
- Only private repos with no deploy secret in CI join it; a repo is added to
  the group's repository access one by one, never "all repositories".

### Deploy runner

- Runs only jobs triggered by `push` to `stg` or `main`, or by
  `workflow_dispatch` or `repository_dispatch` on those branches. **Never** a job that runs for `pull_request` or
  `pull_request_target`, in any repo.
- Runs as its own system user (`<product>-runner`) and its own systemd service.
  If that user is in the `docker` group it is effectively root on the VPS,
  which is why the runner only takes deploy jobs.
- Never builds application code. Images are built, scanned and pushed on
  `ubuntu-latest` (public repo) or the product's image runner (private repo);
  the deploy job only pulls an image by digest, runs database operations and
  recreates containers.
- Stores no credential: a GHCR login uses the job's token and is logged out
  at the end of the job.
- Only dials out to github.com. Deploys never reach the VPS over inbound SSH
  from a GitHub-hosted runner (Hostinger drops SSH from cloud IP ranges).

### Build runner

- Ephemeral: one single-use runner per job, in a container of the host user's
  rootless Docker (`gha-runner`, not in the `docker` group), with every
  capability dropped, `no-new-privileges`, no Docker daemon, no `sudo` and
  only the tools of its image (`runners/build-runner/Dockerfile`: the
  actions-runner release plus `git`, `jq`, `curl` and Python). A job that
  needs `services:`, `container:`, a container action, `apt-get` or the `dev`
  image goes to the product's image runner (private repo) or `ubuntu-latest`
  (public repo). Since the
  [Container Dependencies Standard](engineering-standard/container-dependencies-standard.md)
  runs lint, type checks and tests inside the `dev` image, the build runner
  only takes the light jobs that need none of it.
- Never used by a public repo. A fork pull request can change the workflow
  file, so a public repo with a build runner would run untrusted code on the
  VPS.
- Holds no deploy secret and no write credential to the VPS.
- Keeps the product's pip and npm downloads in two volumes
  (`build-runner-<product>-pip`, `-npm`), mounted into each job. They hold
  packages only, never credentials, and the weekly rebuild empties them, which
  caps their size at a week of downloads. A shared pool has none.

### Image runner

- Ephemeral like the build runner, on the build host, never on a production
  VPS. Each job gets a `--rm` container under the sysbox runtime with its own
  Docker engine: `services:`, `docker build`, `docker run` and `apt-get`
  (passwordless `sudo` inside the container) work as on `ubuntu-latest`.
  Sysbox maps root inside the container to an unprivileged host user, so the
  container needs neither `--privileged` nor the host's Docker socket, and the
  inner engine dies with the job.
- Takes every job that needs Docker, which is most of a private repo's CI:
  building the `dev` image with its layer cache, lint, type checks and tests
  inside it, e2e suites, and building, scanning (Trivy) and publishing the
  `runtime` image to GHCR. Only the light jobs stay on the build runner.
- Being the busiest runner, it is sized for it: at least two slots per
  product with a private repo, and the slots and per-job limits are raised
  before adding repos when jobs queue.
- Each slot keeps its inner `/var/lib/docker` in its own volume
  (`image-runner-<product>-<slot>-docker`), so base images and the build
  cache survive between jobs of that product and a rebuild of an unchanged
  `dev` image takes seconds. Before each job the entrypoint removes images
  older than a week and caps the build cache at `--cache-keep` (default
  10 GB per slot). One volume per slot, because a slot runs one job at a time
  and two containers never share an inner Docker. A shared pool has none.
- Builds before deploy, never instead of it: the image runner pushes an image
  to GHCR and the deploy runner only pulls it by digest. A production VPS never
  builds.
- Same visibility rule as the build runner: private repos only, through the
  `<product>-build` group.
- Holds no deploy secret. Pushing to GHCR uses the job's `GITHUB_TOKEN`.
- Its listener runs as the system user `gha-image`, which is in the host's
  `docker` group and therefore effectively root on the build host. That user
  runs nothing but `listener.sh`; job code only runs inside the sysbox
  containers.
- Its image is rebuilt every week from the latest
  `ghcr.io/actions/actions-runner` release by `image-runner-rebuild.timer`
  (`rebuild.sh`), so the runner never falls behind the releases GitHub
  accepts. Each slot starts its next job on the new image; running jobs are
  not touched.

### Capacity

- Each runner takes one job at a time, inside `docker run --memory --cpus`
  limits, so one product cannot starve another on the shared host.
- Adding runners on the same host does not add CPU or memory. If jobs hang
  while the host is saturated, the fix is a limit or a larger host, not more
  runners.
- Sizing for no wait, per product with private repos: 2 heavy slots of
  2 CPU and 4 GB plus 4 light slots of 0.5 CPU and 512 MB, about 6 CPU and
  10 GB. Two products (Mi Kairo and TerraCore) need about 12 CPU and 20 GB
  with every slot busy at once; the recommended build host is **8 vCPU and
  32 GB**, on which a heavy job may wait a few minutes only when both products
  push at the same time. Add 4 CPU and 8 GB for the `web` pool.
- A host below that runs the light slots and fewer, smaller heavy slots. The
  build host of 2026-12-06 (2 vCPU, 7.7 GB, also running n8n and
  cloudflared, CPU pressure above 50%) can carry the light slots only: install
  those first, they remove the long queues, and move the heavy slots to a
  larger host.

## Public and private repos

| Repo visibility | CI and PR checks | Deploy jobs |
|---|---|---|
| Public | `ubuntu-latest` (free for public repos) | `<product>-vps`, with the workflow allowlist |
| Private | `[self-hosted, image, <product>]` for CI (hosted minutes are blocked by billing); light jobs without Docker on `[self-hosted, build, <product>]` | `<product>-vps`, with the workflow allowlist |

A public repo whose workflows point at a build runner queues forever: the build
groups do not accept public repositories. Changing a repo's visibility changes
its `runner-label` values in the same step.

Every public repo also requires approval for fork pull request workflows from
all external contributors (`fork-pr-contributor-approval` =
`all_external_contributors`).

## Naming

| Item | Format | Example |
|---|---|---|
| Runner group | `<product>-build`, `<product>-deploy` | `okroot-deploy` |
| Deploy runner name | `<product>-vps` | `terracore-vps` |
| Deploy runner label | `<product>-vps`, the only label | `okroot-vps` |
| Build runner labels | `self-hosted`, `build`, `<product>` | `[self-hosted, build, mikairo]` |
| Build runner unit | `build-runner-<product>-<slot>.service` | `build-runner-mikairo-1.service` |
| Shared pool slug | `web` in place of `<product>` | `[self-hosted, image, web]`, group `web-build` |
| Image runner labels | `self-hosted`, `image`, `<product>` | `[self-hosted, image, mikairo]` |
| Image runner unit | `image-runner-<product>-<slot>.service` | `image-runner-mikairo-1.service` |
| System user | `<product>-runner` | `okroot-runner` |
| Install directory | `/opt/actions-runner/<product>-<kind>` | `/opt/actions-runner/okroot-deploy` |
| systemd unit | the one `svc.sh install` creates for that directory | |

## Workflow side

- The reusable workflows of this repo and of `lumina-w/agents` take the runner from the
  `runner-label` input (empty means `ubuntu-latest`). They never hard-code a
  self-hosted label.
- A caller passes its own product's label. A repo-local job sets `runs-on`
  with the same values.

## Registering a runner

The owner registers runners on the VPS. A registration token is a credential:
it is never committed, pasted into a chat with an agent, or stored in a file.

1. Create the group if it does not exist (organization settings, Actions,
   Runner groups), with the repository access, public repository setting and
   workflow allowlist of the table above. A workflow can only be allowlisted
   on a ref where its file exists.
2. Copy `runners/register-deploy-runner.sh` of this repo to the VPS and run it
   as root, for example
   `bash register-deploy-runner.sh --product lumina-os --docker`. It creates
   the system user and the install directory, downloads the latest runner
   release and checks its SHA-256, asks for the registration token without
   echoing it (organization settings, Actions, Runners, New runner),
   registers the runner in `<product>-deploy` with the single label
   `<product>-vps`, installs the systemd service and sets `MemoryMax` and
   `CPUQuota` (`--memory-max`, `--cpu-quota`).
3. To move an existing runner to this standard, run it on the runner's current
   directory and user with `--reconfigure`. Add `--keep-default-labels` while
   workflows still ask for `[self-hosted, <product>-vps]`, then remove the old
   runner entry from GitHub.
4. Confirm the runner shows as online in its group, then point the workflows
   at it.

Build runners are not registered by hand either. The owner installs them with
`runners/build-runner/install.sh` of this repo, as root on the build host,
once per product (and once for the `web` pool):

1. The system user `gha-runner` must have a working rootless Docker
   (`dockerd-rootless-setuptool.sh install` as that user, with
   `loginctl enable-linger gha-runner`) and must not be in the `docker` group;
   the script checks both.
2. Run
   `bash install.sh --product <product> --group-id <id of <product>-build> --token-file /etc/image-runner/lumina-w.token`
   (`--slots`, `--memory` and `--cpus` set the slots and per-job limits;
   `--no-cache` is required for `--product web`). It builds the runner image
   in `gha-runner`'s image store, enables its weekly rebuild (which also
   empties the pip and npm caches), stops and disables the old single-slot
   listener `gha-listener-<product>.service` and starts one
   `build-runner-<product>-<slot>.service` per slot; slots above `--slots`
   from an earlier install are removed.
3. Confirm `jit-<product>-*` runners appear as online in `<product>-build`.

Install the light slots before the heavy ones: they are what removes the
long queues, and they fit on a small host.

Image runners are installed by the owner with `runners/image-runner/install.sh`
of this repo, as root on the build host, once per product:

1. Create a token that may create organization runners (fine-grained PAT of
   the organization with "Self-hosted runners: read and write", or an app
   token with the same permission), with repository access "Public
   repositories" and no repository permission. GitHub cannot scope it to one
   runner group, so one token serves every product on the host: put it in a
   file only root can read, `/etc/image-runner/lumina-w.token`. Never commit it
   or paste it into a chat with an agent.
2. The first time on a host, download the sysbox CE `.deb` for the host's
   release and architecture from its GitHub releases and note its SHA-256.
   Installing sysbox restarts the host's Docker daemon, and the package
   refuses to configure while any container exists, even a stopped one: back
   up their data, `docker compose down` them (named volumes survive) and bring
   them back up after step 3. Plan the window.
3. Run
   `bash install.sh --product <product> --group-id <id of <product>-build> --token-file /etc/image-runner/lumina-w.token --sysbox-deb <file> --sysbox-sha256 <sha> --allow-docker-restart`
   (`--slots`, `--memory` and `--cpus` set the parallel jobs and the per-job
   limits). It installs sysbox, lets sysbox-fs mount FUSE under
   `/var/lib/sysboxfs` in Ubuntu's `fusermount3` AppArmor profile, checks that
   a sysbox container starts, creates `gha-image`, builds the runner image,
   enables its weekly rebuild and starts one
   `image-runner-<product>-<slot>.service` per slot.
4. Confirm `img-<product>-*` runners appear as online in `<product>-build`,
   then point the Docker jobs at `[self-hosted, image, <product>]`.

Replicating it for another product is steps 1, 3 and 4 with that product's
slug and group; sysbox is installed once per host.

A release whose changelog has a `### Build host` subsection changed these
files: copy `runners/` of that tag to the host, rerun the install of each
runner it changed (`image-runner/install.sh` step 3, `build-runner/install.sh`
step 2) with the same arguments and restart the slots while they are idle (a
restart stops the job a slot is running). Other releases need nothing on the
host.

## Adoption

State on 2026-12-06, from the organization's runner API, the hosts and the
workflows on each repo's `dev`:

| Item | State |
|---|---|
| `terracore-vps` | organization runner in `terracore-deploy` with the label `terracore-vps` only; still user `gh-runner` in `/home/gh-runner/actions-runner`, to re-register as `terracore-runner` in `/opt/actions-runner/terracore-deploy` |
| `okroot-vps` | organization runner in `okroot-deploy` (renamed from `okroot`), label `okroot-vps`; still in `/home/okroot-runner/actions-runner`, to re-register in `/opt/actions-runner/okroot-deploy` |
| Deploy group allowlists | every `<product>-deploy` group lists its deploy workflows; `okroot-deploy`'s was empty until 2026-12-05 |
| `lumina-os-vps` | organization runner in `lumina-os-deploy`, user `lumina-os-runner` without the `docker` group; it deploys through a sudoers entry point (`luminaw-os-back` `docs/operations.md`, "Deploy runner"); `main` joins the allowlist when `cd.yml` reaches it |
| Systemd limits | `MemoryMax=2G` and `CPUQuota=100%` on the four deploy runners |
| `terracore-back` `cd-staging.yml` and `cd-production.yml` | still deploy over SSH from `ubuntu-latest`; target `terracore-vps` |
| `mikairo-vps` | organization runner in `mikairo-deploy`, user `mikairo-runner` without the `docker` group, sudoers entry point like `lumina-os-vps` |
| Build runners | one single-slot listener per product with a private repo, `gha-listener-terracore` and `gha-listener-mikairo` (`jit-<product>`), 1 CPU and 2 GB per job, from a script that lives only on the host and passes the JIT config as an argument; `runners/build-runner/` (0.23.0) replaces them with 4 light slots each, not installed yet. `Default` and `lumina-w-build` hold no runner |
| `web` pool | defined in 0.23.0; group `web-build` not created yet |
| Image runners | `mikairo`: two slots (`image-runner-mikairo-1` and `-2`, 2 GB and 1 CPU each); `terracore`: not installed yet, although `terracore-page` is private |
| Build host | 2 CPU and 7 GB, load average near 8 while Mi Kairo CI runs: more slots add parallelism, not speed |
| Private repos | `mikairo-back`, `mikairo-front`, `mikairo-ui`, `mikairo-page`, `mikairo-docs` and `terracore-page` |
| Public repos | every public repo runs CI on `ubuntu-latest` |
