#!/bin/bash
set -euo pipefail
umask 077
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
source "$KIT/mac-env.sh"
PARENT="$HOME/Library/Application Support/QM Voice Studio V2"
APP="$PARENT/app"
WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
mkdir -p "$PARENT" "$HOME/.local/state/qm-voice-studio"
exec 9>"$HOME/.local/state/qm-voice-studio/portable-v2.lock"
flock -n 9 || qm_fail 'Exit Studio before setup.'
echo 'QM Voice Studio V2 — macOS development setup (CPU only)'
docker context ls
read -rp 'Local Docker context [current]: ' CONTEXT
CONTEXT=${CONTEXT:-$(docker context show)}
qm_context "$CONTEXT"
docker buildx version >/dev/null || qm_fail 'Docker Buildx is missing. See README.'
for n in qm-portable-v2-web qm-portable-v2-english qm-portable-v2-telugu; do
  if docker container inspect "$n" >/dev/null 2>&1; then qm_fail "Existing runtime container $n. Inspect before retrying."; fi
done
read -rp 'Edition (english/telugu/mixed) [mixed]: ' EDITION
EDITION=${EDITION:-mixed}
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) qm_fail 'Invalid edition';; esac
if [[ $QM_MAC_ARCH == arm64 ]]; then
  echo 'ARM64 build is experimental; other pinned dependencies may require adaptation. No x86 emulation is used.'
fi
read -rp "Model path [$MODELS]: " REQUESTED
MODELS=$(realpath -m -- "${REQUESTED:-$MODELS}")
WORK=$(realpath -m -- "$WORK")
case "$MODELS" in "$HOME"/*) ;; *) qm_fail 'For this beta use a model path under your home directory';; esac
case "$MODELS$WORK$PARENT" in *,*|*$'\n'*) qm_fail 'Paths cannot contain commas or newlines';; esac
[[ "$WORK" != "$MODELS" && "$WORK/" != "$MODELS/"* && "$MODELS/" != "$WORK/"* ]] || qm_fail 'Model and workspace directories must be separate'
A=qm-voice-studio-portable-v2-dev1.tar.gz
(cd "$KIT"; sha256sum -c "$A.sha256"; sha256sum -c MAC-SHA256SUMS)
S=$(mktemp -d "$PARENT/stage.XXXXXX")
trap 'rm -rf -- "$S"; unset HF_TOKEN' EXIT
tar -xzf "$KIT/$A" -C "$S"
(cd "$S/qm-voice-studio"; sha256sum -c SHA256SUMS)
if [[ -e "$APP" ]]; then
  cmp "$APP/SHA256SUMS" "$S/qm-voice-studio/SHA256SUMS" || qm_fail 'Existing app version differs; upgrade not implemented.'
  (cd "$APP"; sha256sum -c SHA256SUMS)
else
  mv "$S/qm-voice-studio" "$APP"
fi
mkdir -p "$APP/installers/macos" "$MODELS"
install -m 755 "$KIT/prepare_runtime_mac.sh" "$APP/installers/macos/prepare_runtime_mac.sh"
install -m 644 "$KIT/Dockerfile.arm64-cpu" "$APP/installers/macos/Dockerfile.arm64-cpu"
unset HF_TOKEN
for lang in "${LANGS[@]}"; do
  if bash "$APP/model_manager/check_integrity.sh" "$lang" "$MODELS"; then continue; fi
  if [[ -d "$MODELS/$lang" && -n $(find "$MODELS/$lang" -mindepth 1 -print -quit) ]]; then qm_fail "Existing $lang models are incomplete; not overwritten."; fi
  if [[ $lang == telugu ]]; then
    echo 'Obtain access to ai4bharat/IndicF5 on Hugging Face before downloading.'
    read -rsp 'Hugging Face read token: ' HF_TOKEN; echo
    [[ $HF_TOKEN == hf_* ]] || qm_fail 'Invalid token format'
    export HF_TOKEN
  fi
done
printf 'Edition: %s\nCPU architecture: %s\nModels: %s\nWorkspace: %s\n' "$EDITION" "$QM_MAC_ARCH" "$MODELS" "$WORK"
echo 'A fresh install downloads missing images/dependencies and model weights. Allow 60 GiB free space for Mixed.'
read -rp 'Prepare runtime? Type YES: ' answer
[[ $answer == YES ]] || exit 1
bash "$APP/installers/macos/prepare_runtime_mac.sh" "$EDITION" "$MODELS" --install
unset HF_TOKEN
mkdir -p "$WORK" "$HOME/Applications"
install -m 700 "$KIT/mac-env.sh" "$PARENT/mac-env.sh"
install -m 700 "$KIT/mac-run.sh" "$PARENT/mac-run.sh"
printf '%s\n' "$EDITION" "$MODELS" "$CONTEXT" "$QM_MAC_ARCH" > "$S/settings"
mv -f "$S/settings" "$PARENT/settings"
install -m 700 "$KIT/Launch.command" "$HOME/Applications/QM Voice Studio V2.command"
echo 'MACOS DEVELOPMENT SETUP: PASSED'
echo 'Open QM Voice Studio V2.command under ~/Applications. Keep the Terminal open until Exit Studio.'
