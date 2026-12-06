#!/usr/bin/env bash
# Installs the image runner of one product on the build host. Run as root.
#
#   bash install.sh --product mikairo --group-id <id of mikairo-build> \
#     --token-file /etc/image-runner/mikairo.token [--slots 2] \
#     [--memory 4g] [--cpus 2] [--no-cache] [--cache-keep 10gb] \
#     [--sysbox-deb ./sysbox-ce_<version>.linux_amd64.deb --sysbox-sha256 <sha256> --allow-docker-restart]
#
# Idempotent: rerun it to change limits or slots, or to install a new version
# of these files (then restart the slots, while they are idle). The token file
# must already exist (mode 600); this script never asks for or prints the
# token. It also installs image-runner-rebuild.timer, which rebuilds the image
# weekly so the runner release never goes stale. Each slot keeps its inner
# /var/lib/docker in a volume (image-runner-<product>-<slot>-docker) so base
# images and build cache survive between jobs, capped by --cache-keep;
# --no-cache turns that off, and a shared pool (--product web) must use it.
# The sysbox package refuses to configure while any container exists, even a
# stopped one: remove them first (docker compose down keeps named volumes).
# Installing sysbox restarts the host's Docker daemon, which stops every
# running container on the host; --allow-docker-restart acknowledges that.
set -euo pipefail

product="" group_id="" token_file="" slots=2 memory=4g cpus=2 cache=1 cache_keep=10gb
sysbox_deb="" sysbox_sha="" allow_restart=0
while [ $# -gt 0 ]; do
  case "$1" in
    --product) product="$2"; shift 2 ;;
    --group-id) group_id="$2"; shift 2 ;;
    --token-file) token_file="$2"; shift 2 ;;
    --slots) slots="$2"; shift 2 ;;
    --memory) memory="$2"; shift 2 ;;
    --cpus) cpus="$2"; shift 2 ;;
    --no-cache) cache=0; shift ;;
    --cache-keep) cache_keep="$2"; shift 2 ;;
    --sysbox-deb) sysbox_deb="$2"; shift 2 ;;
    --sysbox-sha256) sysbox_sha="$2"; shift 2 ;;
    --allow-docker-restart) allow_restart=1; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

[ "$(id -u)" -eq 0 ] || { echo "Run as root." >&2; exit 1; }
[[ "$product" =~ ^[a-z][a-z0-9-]*$ ]] || { echo "--product must be a product slug." >&2; exit 2; }
[[ "$group_id" =~ ^[0-9]+$ ]] || { echo "--group-id must be the numeric id of ${product}-build." >&2; exit 2; }
[[ "$slots" =~ ^[1-9]$ ]] || { echo "--slots must be 1 to 9." >&2; exit 2; }
if [ "$product" = web ] && [ "$cache" -eq 1 ]; then
  echo "web is the shared pool of several products, which must not share a cache: pass --no-cache." >&2; exit 2
fi
[[ "$cache_keep" =~ ^[0-9]+(b|kb|mb|gb)$ ]] || { echo "--cache-keep must look like 10gb." >&2; exit 2; }
[ -f "$token_file" ] || { echo "Token file $token_file does not exist." >&2; exit 2; }
command -v docker >/dev/null || { echo "Docker is not installed on this host." >&2; exit 1; }
command -v jq >/dev/null || { apt-get update -qq && apt-get install -y -qq jq; }

here="$(cd "$(dirname "$0")" && pwd)"

# 1. sysbox runtime
if ! command -v sysbox-runc >/dev/null; then
  [ -n "$sysbox_deb" ] && [ -n "$sysbox_sha" ] || { echo "sysbox is missing: pass --sysbox-deb and --sysbox-sha256." >&2; exit 2; }
  [ "$allow_restart" -eq 1 ] || { echo "Installing sysbox restarts Docker and stops every container on this host. Pass --allow-docker-restart." >&2; exit 2; }
  echo "$sysbox_sha  $sysbox_deb" | sha256sum -c -
  apt-get install -y "$sysbox_deb"
fi
docker info --format '{{json .Runtimes}}' | jq -e 'has("sysbox-runc")' >/dev/null || { echo "Docker does not list the sysbox-runc runtime." >&2; exit 1; }

# Ubuntu's AppArmor profile for fusermount3 only allows FUSE mounts under a few
# paths, and sysbox-fs mounts under /var/lib/sysboxfs: without this rule every
# sysbox container fails with "fusermount3: mount failed: Permission denied".
if [ -f /etc/apparmor.d/fusermount3 ]; then
  rule='mount fstype=@{fuse_types} -> /var/lib/sysboxfs/**/,'
  if ! grep -qF "$rule" /etc/apparmor.d/local/fusermount3 2>/dev/null; then
    mkdir -p /etc/apparmor.d/local
    printf '%s\n%s\n' "$rule" 'umount /var/lib/sysboxfs/**/,' >> /etc/apparmor.d/local/fusermount3
    apparmor_parser -r /etc/apparmor.d/fusermount3
  fi
fi
docker run --rm --runtime=sysbox-runc alpine:3 true \
  || { echo "A sysbox container does not start; see journalctl -u sysbox-fs." >&2; exit 1; }

# 2. System user: in the docker group it is effectively root on this host, so
#    it runs nothing but the listener; jobs run inside sysbox containers.
id gha-image >/dev/null 2>&1 || useradd --system --create-home --home-dir /var/lib/gha-image --shell /usr/sbin/nologin gha-image
usermod -aG docker gha-image
chown root:gha-image "$token_file"
chmod 0640 "$token_file"

# 3. Runner image and listener
install -d -m 0755 /opt/image-runner
install -m 0644 "$here/Dockerfile" /opt/image-runner/Dockerfile
install -m 0755 "$here/entrypoint.sh" /opt/image-runner/entrypoint.sh
install -m 0755 "${here%/*}/listener.sh" /opt/image-runner/listener.sh
install -m 0755 "$here/rebuild.sh" /opt/image-runner/rebuild.sh
/opt/image-runner/rebuild.sh

# A frozen image keeps an old actions-runner release, which updates itself at
# the start of every job and is eventually refused by GitHub: rebuild weekly.
cat > /etc/systemd/system/image-runner-rebuild.service <<'UNIT'
[Unit]
Description=Rebuild the image runner image from the latest actions-runner release
After=docker.service network-online.target
Requires=docker.service

[Service]
Type=oneshot
ExecStart=/opt/image-runner/rebuild.sh
Nice=19
IOSchedulingClass=idle
UNIT
cat > /etc/systemd/system/image-runner-rebuild.timer <<'UNIT'
[Unit]
Description=Weekly rebuild of the image runner image

[Timer]
OnCalendar=weekly
RandomizedDelaySec=6h
Persistent=true

[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
systemctl enable --now image-runner-rebuild.timer

# 4. One systemd unit per slot
for slot in $(seq 1 "$slots"); do
  unit="image-runner-${product}-${slot}.service"
  cat > "/etc/systemd/system/$unit" <<UNIT
[Unit]
Description=Ephemeral image runner (Docker in sysbox) for ${product}, group ${product}-build, slot ${slot}
After=docker.service network-online.target
Requires=docker.service

[Service]
User=gha-image
Environment=KIND=image
Environment=PRODUCT=${product}
Environment=SLOT=${slot}
Environment=RUNNER_GROUP_ID=${group_id}
Environment=TOKEN_FILE=${token_file}
Environment=MEMORY=${memory}
Environment=CPUS=${cpus}
Environment=CACHE=${cache}
Environment=CACHE_KEEP=${cache_keep}
ExecStart=/opt/image-runner/listener.sh
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
UNIT
  systemctl daemon-reload
  systemctl enable --now "$unit"
  echo "$unit enabled"
done
