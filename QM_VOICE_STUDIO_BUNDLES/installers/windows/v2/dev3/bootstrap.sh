#!/usr/bin/env bash
set -euo pipefail
u=${1:?}
[[ $EUID == 0 && $u != root && $(uname -m) == x86_64 ]]
id "$u" >/dev/null
export DEBIAN_FRONTEND=noninteractive
if ! command -v docker >/dev/null; then
 apt-get update
 apt-get install -y docker.io docker-buildx curl ca-certificates python3
elif ! docker buildx version >/dev/null 2>&1; then
 apt-get update
 if dpkg-query -W -f='${Status}' docker-ce-cli 2>/dev/null | grep -q 'install ok installed'; then apt-get install -y docker-buildx-plugin; else apt-get install -y docker-buildx; fi
fi
if [[ $(ps -p 1 -o comm=) == systemd ]]; then systemctl enable --now docker; else service docker start; fi
getent group docker >/dev/null
usermod -aG docker "$u"
docker info >/dev/null
