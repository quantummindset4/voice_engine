#!/usr/bin/env bash
set -euo pipefail
BASE="$HOME/.local/share/qm-voice-studio-v2"
mapfile -t settings < "$BASE/settings"
[[ ${#settings[@]} == 3 ]] || exit 1
export QM_MODELS_ROOT="${settings[2]}"
export QM_WORKSPACE="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
exec bash "$BASE/app/portable-v2/runtime/launcher.sh" start "${settings[0]}" "${settings[1]}"
