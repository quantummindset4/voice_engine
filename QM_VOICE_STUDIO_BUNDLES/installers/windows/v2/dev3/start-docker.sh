#!/usr/bin/env bash
set -euo pipefail

[[ $EUID == 0 ]] || exit 1

if ! docker info >/dev/null 2>&1; then
    if [[ "$(ps -p 1 -o comm=)" == systemd ]]; then
        systemctl start docker
    else
        service docker start
    fi
fi

for ((i=0;i<30;i++)); do
    if docker info >/dev/null 2>&1; then
        echo "DOCKER READY"
        exit 0
    fi
    sleep 1
done

echo "Docker startup failed" >&2
exit 1
