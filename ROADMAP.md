# Roadmap

Pending work for this repo.

## Next

### Migrate the callers of the shared workflows from `lumina-w/agents`

The shared CI/CD and flow workflows, `repo-sync.yml` and the `start-postgres`
action moved here from `lumina-w/agents` on 2026-12-05
([Shared workflows](docs/shared-workflows.md)). Every caller still points to
`lumina-w/agents/.github/workflows/<file>@v4`, which stays frozen at
`v4.21.0` and keeps working. The migration, in order:

1. **Release.** Done: `v0.12.0` (the first release that contains the
   workflows and the all-PR auto-merge rule), tagged on 2026-12-05.
   `shared-ci-django.yml` already points its `start-postgres` step at it.
2. **repo-sync.** `BRANCH_PROTECTION_TOKEN` is visible to every repo of the
   organization, and `repo-sync.yml` already ran here (dry run, on the push of
   2026-12-05). Run a dry run from the tag
   (`gh workflow run repo-sync.yml --ref v0.12.0`), compare it with the last
   run in `agents`, and then stop the `agents` copy.
3. **One PR per caller repo, against `dev`.** Replace
   `lumina-w/agents/.github/workflows/<file>@v4` with
   `lumina-w/engineering-standards/.github/workflows/<file>@v0.12.0`, and
   `lumina-w/agents/.github/actions/start-postgres@v4` likewise. Check names
   stay the same (`<caller job> / <job name>`), so branch protection does
   not change, but confirm it on the PR. The `automerge-dev.yml` caller
   stays on `pull_request` (forks are excluded, so it never needs
   `pull_request_target`). Callers, from the table in
   [Shared workflows](docs/shared-workflows.md#callers-today) plus a fresh
   search (`gh search code 'lumina-w/agents/.github' --owner lumina-w`):
   terracore-back, terracore-front, terracore-page, okroot-back,
   okroot-front, okroot-page, blog-w, luminaw-page, the three `*-docs` repos,
   luminaw-os-back, luminaw-os-front, the Mikairo repos and any `mikairo-ui`.
   Start with one low-risk repo (blog-w or luminaw-page) and wait for its
   promotion to `main` before the rest.
4. **Promotion.** Each PR reaches `stg` and `main` through the normal
   `dev -> stg -> main` chain; a repo is migrated only when no branch of it
   references `lumina-w/agents` for these workflows.
5. **Close.** When no caller in the organization references the moved files,
   record it here and in `lumina-w/agents`' README. The `v4` tag of `agents`
   can then stay as history; nothing needs it.

Until a caller moves, a fix to one of these workflows reaches it only through
a `v4.21.Z` release of `agents`, cut from `v4.21.0`; do that only for an
urgent fix, and land the same fix here.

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
- Install 0.19.1 on the build host (`install.sh` again, it changes the image
  and the listener together) so the image runners stop exposing the JIT
  config in `ps`. Reinstalling restarts the slots and kills the jobs they are
  running: do it while they are idle.
- The build listeners (`gha-listener-<product>.service`) still pass
  `--jitconfig` on the command line, readable by every user of the build
  host. Their script exists only on that host: bring it into `runners/`,
  with the same fix and tests, and reinstall it from here.
- TerraCore image runners: `terracore-page` is private, so it needs two
  `image-runner-terracore-<slot>` units.
- `okroot-vps` runs from `/home/okroot-runner/actions-runner` and
  `terracore-vps` as user `gh-runner`: re-register both with
  `register-deploy-runner.sh --reconfigure` (the owner, who holds the
  registration token) so they use `<product>-runner` and
  `/opt/actions-runner/<product>-deploy`.
- Capacity: the build host has 2 CPU and 7 GB with a load average near 8
  while Mi Kairo CI runs. More slots there add parallelism, not speed; when
  jobs time out or hit their memory limit, move the build and image runners
  to a larger host.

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
