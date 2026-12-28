#!/usr/bin/env bash
set -euo pipefail

[[ $EUID == 0 ]] || exit 1

if ! id qmstudio >/dev/null 2>&1; then
    useradd -m -s /bin/bash qmstudio
fi

id qmstudio
