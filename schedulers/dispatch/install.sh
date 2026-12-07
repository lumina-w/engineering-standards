#!/usr/bin/env bash
# Installs the scheduler timers that dispatch the scheduled workflows of
# lumina-w/engineering-standards. Run as root on any always-on host with
# systemd (the build host). Idempotent: rerun it to install a new version.
#
#   bash install.sh
#
# Before the first run, put the lumina-w-scheduler App's client id in
# /etc/lumina-scheduler/config.env (APP_CLIENT_ID=...) and its private key in
# /etc/lumina-scheduler/app.pem. See README.md.
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "Run as root." >&2; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
for tool in curl jq openssl systemctl; do
  command -v "$tool" >/dev/null || { echo "$tool is required." >&2; exit 1; }
done

id -u lumina-scheduler >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin lumina-scheduler
install -d -m 0750 -o root -g lumina-scheduler /etc/lumina-scheduler
for file in config.env app.pem; do
  [ -f "/etc/lumina-scheduler/$file" ] || { echo "Missing /etc/lumina-scheduler/$file: see README.md." >&2; exit 1; }
  chown root:lumina-scheduler "/etc/lumina-scheduler/$file"
  chmod 0640 "/etc/lumina-scheduler/$file"
done

install -d -m 0755 /opt/lumina-scheduler
install -m 0755 "$here/dispatch.sh" /opt/lumina-scheduler/dispatch.sh
for unit in "$here"/systemd/*; do
  install -m 0644 "$unit" "/etc/systemd/system/$(basename "$unit")"
done
systemctl daemon-reload
systemctl enable --now lumina-repo-sync-dry-run.timer lumina-merge-release-upgrades.timer
systemctl list-timers 'lumina-*' --no-pager
