#!/bin/bash
set -euo pipefail
PARENT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
source "$PARENT/mac-env.sh"
{ IFS= read -r EDITION; IFS= read -r MODELS; IFS= read -r CONTEXT; IFS= read -r INSTALLED_ARCH; } < "$PARENT/settings"
[[ $QM_MAC_ARCH == "$INSTALLED_ARCH" ]] || qm_fail 'Installed architecture differs from native host.'
qm_context "$CONTEXT"
export QM_MODELS_ROOT="$MODELS" QM_WORKSPACE="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
RUN="$PARENT/app/portable-v2/runtime/launcher.sh"
case "${1:-start}" in
  start) echo 'Open http://127.0.0.1:8770 when STUDIO READY appears. Use Exit Studio when idle.'; exec bash "$RUN" start "$EDITION" cpu;;
  stop|status) exec bash "$RUN" "$1";;
  *) qm_fail 'Use start, stop or status';;
esac
