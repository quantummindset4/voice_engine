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
A=qm-voice-studio-portable-v2-dev3.tar.gz
(cd "$KIT"; sha256sum -c "$A.sha256")
S=$(mktemp -d "$PARENT/stage.XXXXXX")
NEW="$S/qm-voice-studio"
BACKUP="$S/previous"
STUDIO=qm-studio:portable-v2-dev3
OLD_IMAGE=""
IMAGE_BACKUP="qm-studio:dev3-rollback-$$"
HAD_APP=0
COMMITTED=0
SWITCHED=0

mkdir -p "$BACKUP"

rollback() {
    local rc=$?
    trap - EXIT
    unset HF_TOKEN

    if [[ "$COMMITTED" != 1 ]]; then
        echo '[ROLLBACK] Restoring previous installation'

        if [[ "$SWITCHED" == 1 ]]; then
            if [[ -d "$BACKUP/app" ]]; then
                rm -rf -- "$APP"
                mv "$BACKUP/app" "$APP" || rc=1
            elif [[ "$HAD_APP" == 0 ]]; then
                rm -rf -- "$APP"
            fi

            for f in settings windows-run.sh; do
                if [[ -f "$BACKUP/$f" ]]; then
                    cp -p "$BACKUP/$f" "$PARENT/$f" || rc=1
                else
                    rm -f "$PARENT/$f"
                fi
            done
        fi

        if [[ -n "$OLD_IMAGE" ]]; then
            if docker image inspect "$IMAGE_BACKUP" >/dev/null 2>&1; then
                docker tag "$IMAGE_BACKUP" "$STUDIO" || rc=1
            else
                docker tag "$OLD_IMAGE" "$STUDIO" || rc=1
            fi
        fi
    fi

    if [[ "$COMMITTED" == 1 ]]; then
        if docker image inspect "$IMAGE_BACKUP" >/dev/null 2>&1; then
            docker image rm "$IMAGE_BACKUP" >/dev/null 2>&1 || true
        fi
    fi

    if [[ "$rc" == 0 || "$COMMITTED" == 1 ]]; then
        rm -rf -- "$S"
    else
        echo "Recovery directory retained: $S"
    fi

    exit "$rc"
}

trap rollback EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

tar -xzf "$KIT/$A" -C "$S"
(cd "$NEW"; sha256sum -c SHA256SUMS)

if [[ -e "$APP" ]]; then
    [[ -d "$APP" && ! -L "$APP" ]] ||
        { echo 'Unexpected application path'; exit 1; }

    HAD_APP=1
    echo '[UPGRADE] Existing installation detected'
    (cd "$APP"; sha256sum -c SHA256SUMS)
else
    echo '[INSTALL] Fresh application installation'
fi

if docker image inspect "$STUDIO" >/dev/null 2>&1; then
    OLD_IMAGE="$(docker image inspect -f '{{.Id}}' "$STUDIO")"
    docker tag "$OLD_IMAGE" "$IMAGE_BACKUP"
fi

for f in settings windows-run.sh; do
    if [[ -f "$PARENT/$f" ]]; then
        cp -p "$PARENT/$f" "$BACKUP/$f"
    fi
done

for lang in "${LANGS[@]}"; do
    if bash "$NEW/model_manager/check_integrity.sh" "$lang" "$MODELS"; then continue; fi
    if [[ -d "$MODELS/$lang" && -n $(find "$MODELS/$lang" -mindepth 1 -print -quit) ]]; then echo "Incomplete existing $lang models; not overwritten."; exit 1; fi
    if [[ $lang == telugu ]]; then
        echo 'Request access to ai4bharat/IndicF5 on Hugging Face before downloading.'
        [[ ${HF_TOKEN:-} == hf_* ]] || { echo 'Invalid token format'; exit 1; }
        export HF_TOKEN
    fi
done
printf 'Edition: %s\nCompute: %s\nModel store: %s\nWorkspace: %s\n' "$EDITION" "$COMPUTE" "$MODELS" "$WORK"
echo 'Missing resources will be downloaded. Allow 60 GiB free space for a fresh Mixed installation.'
bash "$NEW/installers/common/prepare_runtime.sh" "$EDITION" "$MODELS" --install
unset HF_TOKEN

mkdir -p "$WORK"

install -m 700 "$KIT/windows-run.sh" "$S/windows-run.sh"

printf '%s\n' "$EDITION" "$COMPUTE" "$MODELS" > "$S/settings"

echo '[COMMIT] Activating verified application'

SWITCHED=1

if [[ -d "$APP" ]]; then
    mv "$APP" "$BACKUP/app"
fi

mv "$NEW" "$APP"
mv -f "$S/windows-run.sh" "$PARENT/windows-run.sh"
mv -f "$S/settings" "$CONFIG"

(cd "$APP"; sha256sum -c SHA256SUMS)

COMMITTED=1

echo 'WINDOWS WSL RUNTIME PREPARATION: PASSED'
echo 'Existing models and workspace preserved'
