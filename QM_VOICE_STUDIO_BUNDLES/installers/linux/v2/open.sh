#!/usr/bin/env bash
set -euo pipefail
error(){ zenity --error --title='QM Voice Studio V2' --text="$1" || true; exit 1; }
[[ -f "$HOME/.config/qm-voice-studio-v2/settings" ]] || error 'Run QM Voice Studio V2 Setup first.'
systemctl --user start qm-voice-studio-v2.service || error 'Could not start Studio. See journalctl --user -u qm-voice-studio-v2.service.'
for ((i=0;i<180;i++)); do
    systemctl --user is-active --quiet qm-voice-studio-v2.service || error 'Studio stopped during startup. Check the service journal.'
    if [[ "$(docker inspect -f '{{index .Config.Labels "org.qm.runtime"}} {{.State.Running}}' qm-portable-v2-web 2>/dev/null || true)" == 'qm-portable-v2 true' ]] && curl --noproxy '*' -fsS --max-time 2 http://127.0.0.1:8770/api/health >/dev/null 2>&1; then
        exec xdg-open http://127.0.0.1:8770
    fi
    sleep 2
done
error 'Studio has not become ready. Inspect the service journal; no containers were forcibly stopped.'
