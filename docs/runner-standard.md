# Runner standard

Where the GitHub Actions jobs of the Lúmina W repos run, how a self-hosted
runner is registered, and which jobs may use it. This is the canonical text: the
`runner-label` input of the reusable workflows in
[`lumina-w/agents`](https://github.com/lumina-w/agents) is how a repo applies it.

Last updated: 2026-12-04.

## Scope

- **Applies to** every repo of the `lumina-w` organization that runs GitHub
  Actions: product repos (`*-back`, `*-front`, `*-page`, `*-docs`, `*-ui`),
  the Lúmina W repos (`luminaw-page`, `blog-w`, `luminaw-docs`,
  `luminaw-os-back`, `luminaw-os-front`) and the shared repos (`agents`,
  `engineering-standards`, `w-ui`).
- **Products** and their slugs: `terracore`, `okroot`, `mikairo`, `lumina-os`
  (`luminaw-os-*`) and `lumina-w` (the corporate site, blog and docs).

## Runner kinds

| Kind | Labels | Lifetime | Used for |
|---|---|---|---|
| GitHub-hosted | `ubuntu-latest` | one VM per job | Every job, unless a rule below sends it elsewhere |
| Build runner | `[self-hosted, build, <product>]` | ephemeral: one single-use runner per job | CI of a private repo whose hosted minutes are not available |
| Image runner | `[self-hosted, image, <product>]` | ephemeral: one single-use runner per job, with its own Docker engine | Jobs of a private repo that need Docker: building and testing images, `services:`, pushing to GHCR, `apt-get` |
| Deploy runner | `<product>-vps` only (`--no-default-labels`) | persistent | Deploy jobs that act on the VPS in place |

A job never runs on another product's runner.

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
| `<product>-deploy` | the product's deploy runner | the product's repos that deploy | only while the repo is public | the deploy workflows only, pinned to their refs (`.github/workflows/<file>.yml@refs/heads/stg` and `@refs/heads/main`, plus `dev` for a dispatch deploy) |

- The `Default` group holds no runner.
- A new workflow that needs a deploy runner is added to the group's allowlist
  in the same change that adds the workflow. Removing a workflow removes its
  allowlist entry.

## Rules by kind

### Deploy runner

- Runs only jobs triggered by `push` to `stg` or `main`, `workflow_dispatch` or
  `repository_dispatch`. **Never** a job that runs for `pull_request` or
  `pull_request_target`, in any repo.
- Runs as its own system user (`<product>-runner`) and its own systemd service.
  If that user is in the `docker` group it is effectively root on the VPS,
  which is why the runner only takes deploy jobs.
- Never builds application code. Images are built, scanned and pushed on
  `ubuntu-latest`; the deploy job only pulls an image by digest, runs database
  operations and recreates containers.
- Stores no credential: a GHCR login uses the job's token and is logged out
  at the end of the job.
- Only dials out to github.com. Deploys never reach the VPS over inbound SSH
  from a GitHub-hosted runner (Hostinger drops SSH from cloud IP ranges).

### Build runner

- Ephemeral: one single-use runner per job, in a rootless container, with no
  Docker daemon, no `sudo` and only the tools of the runner image. A job that
  needs `services:`, `container:`, a container action or `apt-get` goes to the
  product's image runner (private repo) or `ubuntu-latest` (public repo).
- Never used by a public repo. A fork pull request can change the workflow
  file, so a public repo with a build runner would run untrusted code on the
  VPS.
- Holds no deploy secret and no write credential to the VPS.

### Image runner

- Ephemeral like the build runner, on the build host, never on a production
  VPS. Each job gets a `--rm` container under the sysbox runtime with its own
  Docker engine: `services:`, `docker build`, `docker run` and `apt-get`
  (passwordless `sudo` inside the container) work as on `ubuntu-latest`.
  Sysbox maps root inside the container to an unprivileged host user, so the
  container needs neither `--privileged` nor the host's Docker socket, and the
  inner engine dies with the job.
- Takes only the jobs that need Docker: image build and test, image publish
  to GHCR, e2e suites that install system packages. Everything else stays on
  the build runner, which is cheaper.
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

### Capacity

- Each runner takes one job at a time. Its systemd unit sets `MemoryMax` and
  `CPUQuota` so one product cannot starve another on the shared VPS.
- Adding runners on the same host does not add CPU or memory. If jobs hang
  while the host is saturated, the fix is a limit or a larger host, not more
  runners.

## Public and private repos

| Repo visibility | CI and PR checks | Deploy jobs |
|---|---|---|
| Public | `ubuntu-latest` (free for public repos) | `<product>-vps`, with the workflow allowlist |
| Private | `[self-hosted, build, <product>]` (hosted minutes are blocked by billing); jobs that need Docker on `[self-hosted, image, <product>]` | `<product>-vps`, with the workflow allowlist |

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
| Image runner labels | `self-hosted`, `image`, `<product>` | `[self-hosted, image, mikairo]` |
| Image runner unit | `image-runner-<product>-<slot>.service` | `image-runner-mikairo-1.service` |
| System user | `<product>-runner` | `okroot-runner` |
| Install directory | `/opt/actions-runner/<product>-<kind>` | `/opt/actions-runner/okroot-deploy` |
| systemd unit | the one `svc.sh install` creates for that directory | |

## Workflow side

- The reusable workflows of `lumina-w/agents` take the runner from the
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

Build runners are not registered by hand: a listener on the build host
(`gha-listener-lumina-w.service`, system user `gha-runner`, rootless Docker)
creates one just-in-time runner per job in a `--rm` container with no volumes,
no host Docker socket, `cap-drop ALL` and `no-new-privileges`. A product build
runner is a second listener of that kind registering into `<product>-build`
with the labels `[self-hosted, build, <product>]`.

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
   a sysbox container starts, creates `gha-image`, builds the runner image and
   starts one `image-runner-<product>-<slot>.service` per slot.
4. Confirm `img-<product>-*` runners appear as online in `<product>-build`,
   then point the Docker jobs at `[self-hosted, image, <product>]`.

Replicating it for another product is steps 1, 3 and 4 with that product's
slug and group; sysbox is installed once per host.

## Adoption

State on 2026-12-04, from the organization's runner API and the workflows on
each repo's `dev`:

| Item | Current | Target |
|---|---|---|
| Group `terracore-deploy` | created, `terracore-back`, allowlist `deploy-on-dispatch.yml` on `dev`, `stg` and `main` | done |
| `terracore-vps` | still the repository-level runner of `terracore-back` (user `gh-runner`, labels `[self-hosted, terracore-vps]`) | re-registered into `terracore-deploy` with `--reconfigure --keep-default-labels`, then `runs-on: [terracore-vps]` and no default labels |
| Group `okroot-deploy` | renamed from `okroot`, runner `okroot-vps` | done |
| Group `lumina-os-deploy` | created, `luminaw-os-back`, allowlist `cd.yml` on `stg` (`main` has no `cd.yml` yet) | add `main` when `cd.yml` reaches it |
| `lumina-os-vps` | not installed; `cd.yml` deploys over SSH from `ubuntu-latest` | installed with `--docker`, then the deploy job moves to it |
| `mikairo` deploy | no deploy runner | `mikairo-vps` in `mikairo-deploy` when Mikairo deploys |
| Build runners | one listener for the whole organization, `[self-hosted, build, lumina-w]`, group `Default`, one job at a time, no public repo can use it | one `<product>-build` group and listener per product, when the product's repos become private |
| Image runners | none | `mikairo` first (its back and front build and test images), then the other products as their repos become private |
| Public repos on the build runner | `terracore-docs`, `terracore-page`, `okroot-docs`, `okroot-page`, `mikairo-docs`, `mikairo-page`, `luminaw-docs`, `luminaw-page` moved to `ubuntu-latest` (PRs of 2026-12-04) | done |
