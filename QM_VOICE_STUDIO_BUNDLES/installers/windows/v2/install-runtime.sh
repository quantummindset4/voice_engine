#!/usr/bin/env bash
set -euo pipefail
umask 077
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
EDITION=${1:?edition required}; COMPUTE=${2:?compute mode required}
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) exit 2;; esac
case "$COMPUTE" in auto|cpu|cuda) ;; *) exit 2;; esac
[[ $(uname -m) == x86_64 && $EUID != 0 ]] || { echo 'Run as a normal AMD64 WSL user.'; exit 1; }
for c in docker sha256sum flock tar python3; do command -v "$c" >/dev/null || { echo "Missing prerequisite: $c"; exit 1; }; done
docker info >/dev/null || { echo 'Docker daemon/user access unavailable. See README.md.'; exit 1; }
PARENT="$HOME/.local/share/qm-voice-studio-v2"
APP="$PARENT/app"; CONFIG="$PARENT/settings"
MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
mkdir -p "$PARENT" "$HOME/.local/state/qm-voice-studio"
exec 9>"$HOME/.local/state/qm-voice-studio/portable-v2.lock"
flock -n 9 || { echo 'Exit Studio before setup.'; exit 1; }
for n in qm-portable-v2-web qm-portable-v2-english qm-portable-v2-telugu; do
    if docker container inspect "$n" >/dev/null 2>&1; then echo "Existing container $n; inspect before retrying."; exit 1; fi
done
A=qm-voice-studio-portable-v2-dev1.tar.gz
(cd "$KIT"; sha256sum -c "$A.sha256")
S=$(mktemp -d "$PARENT/stage.XXXXXX"); trap 'rm -rf -- "$S"; unset HF_TOKEN' EXIT
tar -xzf "$KIT/$A" -C "$S"
(cd "$S/qm-voice-studio"; sha256sum -c SHA256SUMS)
if [[ -e "$APP" ]]; then
    cmp "$APP/SHA256SUMS" "$S/qm-voice-studio/SHA256SUMS" || { echo 'Different existing application version; upgrade is not implemented.'; exit 1; }
    (cd "$APP"; sha256sum -c SHA256SUMS)
else
    mv "$S/qm-voice-studio" "$APP"
fi
unset HF_TOKEN
for lang in "${LANGS[@]}"; do
    if bash "$APP/model_manager/check_integrity.sh" "$lang" "$MODELS"; then continue; fi
    if [[ -d "$MODELS/$lang" && -n $(find "$MODELS/$lang" -mindepth 1 -print -quit) ]]; then echo "Incomplete existing $lang models; not overwritten."; exit 1; fi
    if [[ $lang == telugu ]]; then
        echo 'Request access to ai4bharat/IndicF5 on Hugging Face before downloading.'
        read -rsp 'Hugging Face read token: ' HF_TOKEN; echo
        [[ $HF_TOKEN == hf_* ]] || { echo 'Invalid token format'; exit 1; }
        export HF_TOKEN
    fi
done
printf 'Edition: %s\nCompute: %s\nModel store: %s\nWorkspace: %s\n' "$EDITION" "$COMPUTE" "$MODELS" "$WORK"
echo 'Missing resources will be downloaded. Allow 60 GiB free space for a fresh Mixed installation.'
read -rp 'Continue runtime preparation? Type YES: ' answer
[[ $answer == YES ]] || exit 1
bash "$APP/installers/common/prepare_runtime.sh" "$EDITION" "$MODELS" --install
unset HF_TOKEN
mkdir -p "$WORK"
install -m 700 "$KIT/windows-run.sh" "$PARENT/windows-run.sh"
printf '%s\n' "$EDITION" "$COMPUTE" "$MODELS" > "$S/settings"
mv -f "$S/settings" "$CONFIG"
echo 'WINDOWS WSL RUNTIME PREPARATION: PASSED'
