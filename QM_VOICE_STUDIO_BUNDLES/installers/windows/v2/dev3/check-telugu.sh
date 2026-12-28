#!/usr/bin/env bash
set -euo pipefail

APP="$HOME/.local/share/qm-voice-studio-v2/app"
MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"

[[ -f "$APP/model_manager/check_integrity.sh" ]] || exit 1

exec bash "$APP/model_manager/check_integrity.sh" \
    telugu "$MODELS"
