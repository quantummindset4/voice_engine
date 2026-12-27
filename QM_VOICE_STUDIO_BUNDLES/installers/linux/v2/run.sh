#!/usr/bin/env bash
set -euo pipefail
BASE=/opt/qm-voice-studio-v2
CONF="$HOME/.config/qm-voice-studio-v2/settings"
[[ -f "$CONF" ]] || { echo 'Run QM Voice Studio V2 Setup first'; exit 1; }
mapfile -t settings < "$CONF"
[[ ${#settings[@]} == 3 ]] || exit 1
export QM_MODELS_ROOT="${settings[2]}"
export QM_WORKSPACE="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
exec bash "$BASE/portable-v2/runtime/launcher.sh" start "${settings[0]}" "${settings[1]}"
