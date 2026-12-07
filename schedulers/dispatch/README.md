# Scheduler timers

GitHub runs scheduled workflows on a best-effort basis and skips most of them
in this repository: on 2026-12-07 the 20-minute schedule of
`merge-release-upgrades.yml` ran twice in 24 hours, and the daily repo-sync
dry run did not run at all. These systemd timers dispatch both workflows from
an always-on host; the GitHub schedules stay as a fallback.

## Contents

<!-- toc -->
- [What runs](#what-runs)
- [Identity](#identity)
- [Installing](#installing)
<!-- tocstop -->

## What runs

| Timer | When | Dispatches |
|---|---|---|
| `lumina-repo-sync-dry-run.timer` | Daily at 12:10 UTC (07:10 in Bogota) | `repo-sync.yml` with `dry_run=true`, which refreshes the drift issue |
| `lumina-merge-release-upgrades.timer` | Every hour | `merge-release-upgrades.yml`, which merges green upgrade PRs |

Each run of one watches the other: the drift issue lists
`merge-release-upgrades.yml` when its last success is older than 3 hours, and
`merge-release-upgrades.yml` fails its `watch-repo-sync` job when repo-sync
last succeeded more than 26 hours ago. A stopped timer shows up either way.

## Identity

`dispatch.sh` acts as the `lumina-w-scheduler` GitHub App, installed only on
`engineering-standards` with one permission, "Actions: read and write". Each
run mints a ten-minute installation token scoped to that repository and that
permission, and never prints it. A dedicated App keeps the key on the host
from doing anything but starting workflows: the release App's key would let
anyone on the host merge PRs across the organization.

## Installing

The owner does this once, as root on the build host:

1. Create the GitHub App `lumina-w-scheduler` in the organization: no
   webhook, repository permission "Actions: read and write" only, installed
   on `engineering-standards` only. Generate a private key.
2. Write `/etc/lumina-scheduler/config.env` with `APP_CLIENT_ID=<client id>`
   and copy the key to `/etc/lumina-scheduler/app.pem`.
3. Copy this folder from a release tag to the host and run
   `bash install.sh`. It creates the `lumina-scheduler` system user, makes
   the config readable only by root and that user, installs `dispatch.sh` in
   `/opt/lumina-scheduler/` and enables both timers.
4. Check one run: `systemctl start lumina-repo-sync-dry-run.service`, then
   `journalctl -u lumina-repo-sync-dry-run.service` says `Dispatched` and the
   run appears in the repository's Actions tab.

Rerun `install.sh` from a newer tag when a release changes this folder; its
changelog section says so under `### Build host`.
