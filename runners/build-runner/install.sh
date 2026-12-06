#!/usr/bin/env bash
# Installs the build runner (light jobs, no Docker) of one product, or of a
# shared pool, on the build host. Run as root.
#
#   bash install.sh --product mikairo --group-id <id of mikairo-build> \
#     --token-file /etc/image-runner/lumina-w.token [--slots 4] \
#     [--memory 512m] [--cpus 0.5] [--no-cache] [--user gha-runner]
#
# Jobs run in --rm containers of the given user's rootless Docker, with every
# capability dropped and no-new-privileges. That user must already have a
# working rootless Docker (dockerd-rootless-setuptool.sh install, with linger
# enabled); this script checks it and never runs the host's rootful daemon.
# Idempotent: rerun it to change limits or slots, or to install a new version
# of these files (then restart the slots while they are idle: a restart stops
# the job a slot is running). It replaces the older per-product listener
# (gha-listener-<product>.service), which it stops and disables.
# Each product keeps its pip and npm caches in volumes
# (build-runner-<product>-pip, -npm) that the weekly rebuild empties;
# --no-cache turns them off, and a shared pool (--product web) must use it.
set -euo pipefail

product="" group_id="" token_file="" slots=4 memory=512m cpus=0.5 cache=1 user=gha-runner
while [ $# -gt 0 ]; do
  case "$1" in
    --product) product="$2"; shift 2 ;;
    --group-id) group_id="$2"; shift 2 ;;
    --token-file) token_file="$2"; shift 2 ;;
    --slots) slots="$2"; shift 2 ;;
    --memory) memory="$2"; shift 2 ;;
    --cpus) cpus="$2"; shift 2 ;;
    --no-cache) cache=0; shift ;;
    --user) user="$2"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

[ "$(id -u)" -eq 0 ] || { echo "Run as root." >&2; exit 1; }
[[ "$product" =~ ^[a-z][a-z0-9-]*$ ]] || { echo "--product must be a product or pool slug." >&2; exit 2; }
[[ "$group_id" =~ ^[0-9]+$ ]] || { echo "--group-id must be the numeric id of ${product}-build." >&2; exit 2; }
[[ "$slots" =~ ^[1-9]$ ]] || { echo "--slots must be 1 to 9." >&2; exit 2; }
if [ "$product" = web ] && [ "$cache" -eq 1 ]; then
  echo "web is the shared pool of several products, which must not share a cache: pass --no-cache." >&2; exit 2
fi
[ -f "$token_file" ] || { echo "Token file $token_file does not exist." >&2; exit 2; }
id "$user" >/dev/null 2>&1 || { echo "User $user does not exist; create it with a rootless Docker first." >&2; exit 1; }
command -v jq >/dev/null || { apt-get update -qq && apt-get install -y -qq jq; }

here="$(cd "$(dirname "$0")" && pwd)"
uid="$(id -u "$user")"
docker_host="unix:///run/user/${uid}/docker.sock"
as_user() { runuser -u "$user" -- env XDG_RUNTIME_DIR="/run/user/${uid}" DOCKER_HOST="$docker_host" "$@"; }

# 1. The user's rootless Docker: never the host's daemon, where a container
#    escape would be root on the host.
as_user docker info --format '{{json .SecurityOptions}}' | grep -q rootless \
  || { echo "$user has no running rootless Docker at $docker_host." >&2; exit 1; }
id -nG "$user" | tr ' ' '\n' | grep -qx docker \
  && { echo "$user is in the docker group (root on this host); use a user without it." >&2; exit 1; }
chown "root:$user" "$token_file"
chmod 0640 "$token_file"

# 2. Runner image, built in the user's own image store, and its weekly rebuild
install -d -m 0755 /opt/build-runner
install -m 0644 "$here/Dockerfile" /opt/build-runner/Dockerfile
install -m 0755 "$here/entrypoint.sh" /opt/build-runner/entrypoint.sh
install -m 0755 "${here%/*}/listener.sh" /opt/build-runner/listener.sh
install -m 0755 "$here/rebuild.sh" /opt/build-runner/rebuild.sh
as_user /opt/build-runner/rebuild.sh

cat > /etc/systemd/system/build-runner-rebuild.service <<UNIT
[Unit]
Description=Rebuild the build runner image and empty its caches
After=network-online.target

[Service]
Type=oneshot
User=${user}
Environment=XDG_RUNTIME_DIR=/run/user/${uid}
Environment=DOCKER_HOST=${docker_host}
ExecStart=/opt/build-runner/rebuild.sh
Nice=19
IOSchedulingClass=idle
UNIT
cat > /etc/systemd/system/build-runner-rebuild.timer <<'UNIT'
[Unit]
Description=Weekly rebuild of the build runner image

[Timer]
OnCalendar=weekly
RandomizedDelaySec=6h
Persistent=true

[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
systemctl enable --now build-runner-rebuild.timer

# 3. The older single-slot listener of this product, if any
old="gha-listener-${product}.service"
if systemctl list-unit-files "$old" --no-legend 2>/dev/null | grep -q "$old"; then
  systemctl disable --now "$old"
  echo "$old stopped and disabled"
fi

# 4. One systemd unit per slot
for slot in $(seq 1 "$slots"); do
  unit="build-runner-${product}-${slot}.service"
  cat > "/etc/systemd/system/$unit" <<UNIT
[Unit]
Description=Ephemeral build runner (light jobs) for ${product}, group ${product}-build, slot ${slot}
After=network-online.target

[Service]
User=${user}
Environment=XDG_RUNTIME_DIR=/run/user/${uid}
Environment=DOCKER_HOST=${docker_host}
Environment=KIND=build
Environment=PRODUCT=${product}
Environment=SLOT=${slot}
Environment=RUNNER_GROUP_ID=${group_id}
Environment=TOKEN_FILE=${token_file}
Environment=MEMORY=${memory}
Environment=CPUS=${cpus}
Environment=CACHE=${cache}
ExecStart=/opt/build-runner/listener.sh
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
UNIT
  systemctl daemon-reload
  systemctl enable --now "$unit"
  echo "$unit enabled"
done
# Slots above --slots from an earlier install are stopped.
for unit in $(systemctl list-unit-files "build-runner-${product}-*.service" --no-legend | awk '{print $1}'); do
  n="${unit#build-runner-${product}-}"; n="${n%.service}"
  if [[ "$n" =~ ^[0-9]+$ ]] && [ "$n" -gt "$slots" ]; then
    systemctl disable --now "$unit"
    rm -f "/etc/systemd/system/$unit"
    echo "$unit removed"
  fi
done
systemctl daemon-reload
