#!/usr/bin/env bash
set -euo pipefail
umask 077
BASE=/opt/qm-voice-studio-v2
TITLE='QM Voice Studio V2 Setup'
ICON="$BASE/branding/icon-256.png"
STATE="$HOME/.config/qm-voice-studio-v2"
WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
LOGDIR="$HOME/QM_VOICE_STUDIO/portable-v2/logs"
z(){ zenity --title="$TITLE" --window-icon="$ICON" "$@"; }
fail(){ z --error --width=550 --text="$*" || true; exit 1; }
[[ $EUID != 0 ]] || fail 'Run Setup as your normal desktop user, not root.'
[[ $(uname -m) == x86_64 ]] || fail 'This beta supports AMD64 Linux only.'
for c in docker flock systemctl python3 sha256sum realpath curl xdg-open xdg-user-dir; do command -v "$c" >/dev/null || fail "Missing prerequisite: $c. Install a compatible Docker Engine and Linux desktop dependencies first."; done
docker info >/dev/null 2>&1 || fail 'Docker is unavailable to your user. Start Docker and configure authorized access, then reopen Setup.'
systemctl --user show-environment >/dev/null 2>&1 || fail 'A working systemd user session is required.'
mkdir -p "$STATE" "$LOGDIR"
exec 9>"$STATE/setup.lock"; flock -n 9 || fail 'Setup is already open.'
# Share the normal launch lock during installation, preventing a concurrent V2 launch.
LOCKDIR="$HOME/.local/state/qm-voice-studio"; mkdir -p "$LOCKDIR"
exec 8>"$LOCKDIR/portable-v2.lock"; flock -n 8 || fail 'Exit Portable V2 when idle before installing.'
for ed in english telugu mixed; do
    if systemctl --user is-active --quiet "qm-voice-studio-$ed.service"; then fail "Exit Linux Beta 1 ($ed) when idle first."; fi
done
for name in qm-portable-v2-web qm-portable-v2-english qm-portable-v2-telugu; do
    if docker container inspect "$name" >/dev/null 2>&1; then fail "Previous runtime container exists: $name. Inspect it before installing."; fi
done
EDITION=$(z --list --radiolist --width=540 --height=300 --text='Choose the installed language edition.' --column='' --column=Edition --column=Description FALSE english 'English only' FALSE telugu 'Telugu only' TRUE mixed 'English and Telugu') || exit 0
case "$EDITION" in english|telugu|mixed) ;; *) exit 1;; esac
MODE=$(z --list --radiolist --width=560 --height=300 --text='Choose compute mode. Auto probes actual CUDA computation at startup.' --column='' --column=Mode --column=Description TRUE auto 'Recommended: GPU if compatible, otherwise CPU' FALSE cpu 'CPU only' FALSE cuda 'Require compatible NVIDIA GPU') || exit 0
case "$MODE" in auto|cpu|cuda) ;; *) exit 1;; esac
DEFAULT="$HOME/QM_VOICE_STUDIO/portable-v2/models"
if [[ -d "$HOME/QM_VOICE_STUDIO/mixed/models" ]]; then DEFAULT="$HOME/QM_VOICE_STUDIO/mixed/models"; fi
MODELS=$(z --entry --width=620 --text='Model directory (existing verified store or new empty directory). Existing models will not be overwritten.' --entry-text="$DEFAULT") || exit 0
[[ -n "$MODELS" && "$MODELS" == /* ]] || fail 'Enter a nonempty absolute directory path.'
MODELS=$(realpath -m -- "$MODELS")
case "$MODELS" in *,*|*$'\n'*) fail 'Model paths cannot contain commas or newlines.';; esac
WORK=$(realpath -m -- "$WORK")
[[ "$WORK" != "$MODELS" && "$WORK/" != "$MODELS/"* && "$MODELS/" != "$WORK/"* ]] || fail 'Models and workspace must be separate.'
LOG="$LOGDIR/install-$(date +%Y%m%d-%H%M%S)-$$.log"
MODEFLAG=--reuse-only
NEED_TOKEN=no
if ! bash "$BASE/model_manager/check_integrity.sh" "$EDITION" "$MODELS" >"$LOG" 2>&1; then
    MODEFLAG=--install
    LANGS=("$EDITION"); [[ "$EDITION" != mixed ]] || LANGS=(english telugu)
    for lang in "${LANGS[@]}"; do
        if bash "$BASE/model_manager/check_integrity.sh" "$lang" "$MODELS" >>"$LOG" 2>&1; then continue; fi
        if [[ -d "$MODELS/$lang" && -n "$(find "$MODELS/$lang" -mindepth 1 -print -quit)" ]]; then fail "Existing $lang model store is incomplete or corrupt. Choose an empty location or repair it explicitly. Log: $LOG"; fi
        [[ "$lang" != telugu ]] || NEED_TOKEN=yes
    done
fi
for img in qm-studio:portable-v2; do docker image inspect "$img" >/dev/null 2>&1 || MODEFLAG=--install; done
if [[ "$EDITION" != telugu ]]; then docker image inspect qm-chatterbox-turbo:bundle-v1 >/dev/null 2>&1 || MODEFLAG=--install; fi
if [[ "$EDITION" != english ]]; then docker image inspect qm-indicf5:bundle-v1 >/dev/null 2>&1 || MODEFLAG=--install; fi
TOKEN=''
if [[ "$MODEFLAG" == --install ]]; then
    docker buildx version >/dev/null 2>&1 || fail 'Missing Docker Buildx plugin. Install it from your Docker package family first.'
    z --question --width=600 --text='Missing images or models require internet access. Allow preparation? Recommended free space for a fresh installation: English 30 GiB, Telugu 35 GiB, Mixed 60 GiB. Existing data is not overwritten.' || exit 0
fi
if [[ "$NEED_TOKEN" == yes ]]; then
    TOKEN=$(z --password --text='Enter your Hugging Face read token after requesting access to ai4bharat/IndicF5.') || exit 0
    [[ "$TOKEN" == hf_* ]] || fail 'Expected a Hugging Face token beginning hf_.'
fi
z --question --width=600 --text="Install QM Voice Studio V2?\nEdition: $EDITION\nCompute: $MODE\nModels: $MODELS\nWorkspace: $WORK\nExisting voices and history are preserved." || exit 0
# Run once, no retry loop and no token persisted. The downloader may receive the token in its environment.
(HF_TOKEN="$TOKEN" bash "$BASE/installers/common/prepare_runtime.sh" "$EDITION" "$MODELS" "$MODEFLAG") >>"$LOG" 2>&1 &
PID=$!; unset TOKEN HF_TOKEN
# Progress is deliberately indeterminate: neither Docker build nor download speed is guessed.
{ while kill -0 "$PID" 2>/dev/null; do printf '# Preparing images and verifying models. Log: %s\n' "$LOG"; sleep 2; done; printf '100\n'; } | z --progress --pulsate --no-cancel --auto-close --width=650 --text='Preparing runtime...' || true
if ! wait "$PID"; then fail "Runtime preparation failed. Existing user data was preserved. See $LOG"; fi
mkdir -p "$WORK" "$HOME/.config/systemd/user" "$HOME/.local/share/applications"
TMP=$(mktemp "$STATE/settings.XXXXXX")
printf '%s\n' "$EDITION" "$MODE" "$MODELS" > "$TMP"; mv -f -- "$TMP" "$STATE/settings"
install -m 644 "$BASE/installers/linux/qm-voice-studio-v2.service" "$HOME/.config/systemd/user/qm-voice-studio-v2.service"
systemctl --user daemon-reload
install -m 644 "$BASE/installers/linux/qm-voice-studio-v2.desktop" "$HOME/.local/share/applications/qm-voice-studio-v2.desktop"
DESKTOP=$(xdg-user-dir DESKTOP)
if [[ -d "$DESKTOP" && "$DESKTOP" != "$HOME" ]]; then
    install -m 755 "$BASE/installers/linux/qm-voice-studio-v2.desktop" "$DESKTOP/QM Voice Studio V2.desktop"
    if command -v gio >/dev/null; then gio set "$DESKTOP/QM Voice Studio V2.desktop" metadata::trusted true 2>/dev/null || true; fi
fi
printf '\nLINUX BETA 2 SETUP: PASSED\n' >>"$LOG"
# Release both locks before opening Studio. Do not leave locks with the browser.
flock -u 8; flock -u 9; exec 8>&- 9>&-
z --info --width=550 --text="Installation complete. Open QM Voice Studio V2 from Applications or your desktop.\n\nLog: $LOG" || true
