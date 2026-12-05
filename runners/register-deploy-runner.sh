#!/usr/bin/env bash
# Registers (or re-registers) a product's deploy runner on the VPS at the
# lumina-w organization level, following docs/runner-standard.md.
#
# Run as root on the VPS. The registration token is read from the terminal and
# never echoed, written to disk or passed on the command line; take it from
# GitHub: organization settings, Actions, Runners, New runner.
#
# Usage:
#   register-deploy-runner.sh --product <slug> [--user <name>] [--dir <path>]
#                             [--docker] [--reconfigure] [--keep-default-labels]
#                             [--memory-max <size>] [--cpu-quota <percent>]
#
#   --product              Product slug: terracore, okroot, mikairo, lumina-os.
#                          Group <slug>-deploy, runner name and label <slug>-vps.
#   --user                 System user of the runner (default <slug>-runner).
#   --dir                  Install directory (default /opt/actions-runner/<slug>-deploy).
#   --docker               Add the user to the docker group (root-equivalent:
#                          deploy jobs only, see the standard).
#   --reconfigure          The directory already holds a configured runner (for
#                          example a repository-level one): stop and uninstall
#                          its service and drop its local registration first.
#   --keep-default-labels  Keep the self-hosted, Linux and X64 labels, so
#                          workflows that still say [self-hosted, <slug>-vps]
#                          keep matching during a migration.
#   --memory-max           systemd MemoryMax for the service (default 2G).
#   --cpu-quota            systemd CPUQuota for the service (default 100%).
set -euo pipefail

ORG_URL="https://github.com/lumina-w"
product="" user="" dir="" docker=0 reconfigure=0 default_labels=0
memory_max="2G" cpu_quota="100%"

die() { echo "register-deploy-runner: $*" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --product) product="${2:-}"; shift 2 ;;
    --user) user="${2:-}"; shift 2 ;;
    --dir) dir="${2:-}"; shift 2 ;;
    --docker) docker=1; shift ;;
    --reconfigure) reconfigure=1; shift ;;
    --keep-default-labels) default_labels=1; shift ;;
    --memory-max) memory_max="${2:-}"; shift 2 ;;
    --cpu-quota) cpu_quota="${2:-}"; shift 2 ;;
    -h|--help) sed -n '2,30p' "$0"; exit 0 ;;
    *) die "unknown argument: $1" ;;
  esac
done

[[ "$product" =~ ^[a-z][a-z0-9-]*$ ]] || die "--product must be a lowercase slug"
[ "$(id -u)" -eq 0 ] || die "run as root"
for cmd in curl tar sha256sum systemctl useradd runuser; do
  command -v "$cmd" >/dev/null || die "missing command: $cmd"
done

name="${product}-vps"
group="${product}-deploy"
user="${user:-${product}-runner}"
dir="${dir:-/opt/actions-runner/${product}-deploy}"

if ! id "$user" >/dev/null 2>&1; then
  useradd --system --create-home --shell /usr/sbin/nologin "$user"
  echo "Created system user $user"
fi
if [ "$docker" -eq 1 ]; then
  getent group docker >/dev/null || die "the docker group does not exist"
  usermod -aG docker "$user"
fi

mkdir -p "$dir"
chown "$user:" "$dir"

if [ -f "$dir/.runner" ] || [ -f "$dir/.runner_migrated" ]; then
  [ "$reconfigure" -eq 1 ] || die "$dir already holds a configured runner; pass --reconfigure"
  if [ -f "$dir/.service" ]; then
    (cd "$dir" && ./svc.sh stop || true)
    (cd "$dir" && ./svc.sh uninstall)
  fi
  rm -f "$dir/.runner" "$dir/.runner_migrated" "$dir/.credentials" "$dir/.credentials_migrated" "$dir/.credentials_rsaparams"
  echo "Dropped the old local registration. Delete the old runner entry in GitHub if it is still listed."
fi

if [ ! -x "$dir/config.sh" ]; then
  release_json="$(curl -fsSL https://api.github.com/repos/actions/runner/releases/latest)"
  version="$(printf '%s' "$release_json" | sed -n 's/.*"tag_name": *"v\([0-9.]*\)".*/\1/p' | head -n1)"
  [ -n "$version" ] || die "could not read the latest runner version"
  expected="$(printf '%s' "$release_json" | grep -o 'BEGIN SHA linux-x64 -->[0-9a-f]\{64\}' | head -n1 | sed 's/.*-->//')"
  [ -n "$expected" ] || die "could not read the checksum of runner $version"
  tarball="actions-runner-linux-x64-${version}.tar.gz"
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  curl -fsSL -o "$tmp/$tarball" "https://github.com/actions/runner/releases/download/v${version}/${tarball}"
  echo "${expected}  $tmp/$tarball" | sha256sum -c - >/dev/null || die "checksum mismatch for $tarball"
  tar -xzf "$tmp/$tarball" -C "$dir"
  chown -R "$user:" "$dir"
  "$dir/bin/installdependencies.sh" >/dev/null
  echo "Installed runner $version in $dir"
fi

read -rsp "Organization registration token for $group: " token
echo
[ -n "$token" ] || die "empty token"

label_args=(--labels "$name")
[ "$default_labels" -eq 1 ] || label_args+=(--no-default-labels)

# The token reaches config.sh on its argument list for the few seconds the
# registration takes; it is single-use and expires in one hour.
runuser -u "$user" -- bash -c 'cd "$1" && shift && ./config.sh "$@"' _ "$dir" \
  --unattended --replace --url "$ORG_URL" --token "$token" \
  --runnergroup "$group" --name "$name" --work _work "${label_args[@]}"
unset token

(cd "$dir" && ./svc.sh install "$user" && ./svc.sh start)
unit="$(cat "$dir/.service")"

mkdir -p "/etc/systemd/system/${unit}.d"
cat > "/etc/systemd/system/${unit}.d/limits.conf" <<EOF
[Service]
MemoryMax=${memory_max}
CPUQuota=${cpu_quota}
EOF
systemctl daemon-reload
systemctl restart "$unit"

systemctl --no-pager --lines=0 status "$unit"
echo "Runner $name registered in group $group as $user ($unit)."
