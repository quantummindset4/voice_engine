#!/usr/bin/env bash
# macOS adapter: preserve the common source and select a native Linux image architecture.
set -euo pipefail
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
CORE="$BASE/portable-v2"
EDITION="${1:-mixed}"
MODELS="${2:?Supply the model directory}"
MODE="${3:---reuse-only}"
fail(){ echo "[ERROR] $*" >&2; exit 1; }
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) fail 'Invalid edition';; esac
case "$MODE" in --reuse-only|--install) ;; *) fail 'Use --reuse-only or --install';; esac
[[ "$(uname -s)" == Darwin ]] || fail 'Run on macOS only'
ARCH="${QM_MAC_ARCH:?Run the macOS setup adapter first}"
case "$ARCH" in amd64|arm64) ;; *) fail 'Unsupported architecture';; esac
export DOCKER_DEFAULT_PLATFORM="linux/$ARCH"
if [[ "$ARCH" == arm64 ]]; then
    ENGINE_DOCKERFILE="$BASE/installers/macos/Dockerfile.arm64-cpu"
    TORCH_VER=2.6.0+cpu; AUDIO_VER=2.6.0
else
    ENGINE_DOCKERFILE="$BASE/engines/Dockerfile"
    TORCH_VER=2.6.0+cu124; AUDIO_VER=2.6.0+cu124
fi
for cmd in docker sha256sum realpath flock; do command -v "$cmd" >/dev/null || fail "Missing $cmd"; done
docker info >/dev/null || fail 'Docker unavailable'
[[ $(docker info --format '{{.OSType}}') == linux ]] || fail 'Linux Docker runtime required'
(cd "$BASE"; sha256sum -c SHA256SUMS)
MODELS="$(realpath -m "$MODELS")"
case "$MODELS" in *,*|*$'\n'*) fail 'Unsupported model path';; esac
if [[ "$MODE" == --install ]]; then
    mkdir -p "$MODELS"
else
    test -d "$MODELS" || fail 'Model directory missing'
fi
echo '===== PREPARE ENGINE IMAGES ====='
for lang in "${LANGS[@]}"; do
    case "$lang" in
        english) IMG=qm-chatterbox-turbo:bundle-v1; UV=0.13.17; PYVER=3.11.18; VENV=/opt/chatterbox;;
        telugu) IMG=qm-indicf5:bundle-v1; UV=0.13.15; PYVER=3.10.22; VENV=/opt/indicf5;;
    esac
    if docker image inspect "$IMG" >/dev/null 2>&1; then
        echo "[REUSE] $IMG"
    else
        [[ "$MODE" == --install ]] || fail "Missing $IMG"
        docker build --platform "linux/$ARCH" --progress=plain \
            --build-arg "UV_VERSION=$UV" --build-arg "PYTHON_VERSION=$PYVER" \
            --build-arg "VENV_PATH=$VENV" -f "$ENGINE_DOCKERFILE" \
            -t "$IMG" "$BASE/engines/$lang"
    fi
    [[ "$(docker image inspect -f '{{.Architecture}}' "$IMG")" == "$ARCH" ]] || fail "Unexpected architecture: $IMG"
    docker run --rm --pull never --network none --runtime=runc \
        -e CUDA_VISIBLE_DEVICES= "$IMG" "$VENV/bin/python" -c \
        'import torch,torchaudio; import sys; assert torch.__version__==sys.argv[1], torch.__version__; assert torchaudio.__version__==sys.argv[2], torchaudio.__version__; assert not torch.cuda.is_available(); assert torch.ones(4).sum().item()==4; print("ENGINE CPU SMOKE: PASSED")' "$TORCH_VER" "$AUDIO_VER"
done
echo '===== PREPARE STUDIO IMAGE ====='
STUDIO=qm-studio:portable-v2
CONTEXT="$CORE/source/studio"
FP="$(cd "$CONTEXT"; sha256sum Dockerfile web_container.py favicon.png | sha256sum | cut -d' ' -f1)"
if docker image inspect "$STUDIO" >/dev/null 2>&1; then
    [[ "$(docker image inspect -f '{{index .Config.Labels "org.qm.studio.source"}}' "$STUDIO")" == "$FP" ]] || fail 'Existing Studio image fingerprint mismatch; not overwritten'
    echo "[REUSE] $STUDIO"
else
    [[ "$MODE" == --install ]] || fail "Missing $STUDIO"
    docker build --platform "linux/$ARCH" --pull=false \
        --label "org.qm.studio.source=$FP" -t "$STUDIO" "$CONTEXT"
fi
[[ "$(docker image inspect -f '{{.Architecture}}' "$STUDIO")" == "$ARCH" ]] || fail 'Unexpected Studio architecture'
docker run --rm --pull never --network none --entrypoint python3 "$STUDIO" -c \
    'import subprocess; subprocess.run(["ffmpeg","-version"],stdout=subprocess.DEVNULL,check=True); print("STUDIO DEPENDENCIES: PASSED")'
echo '===== PREPARE MODELS ====='
if bash "$BASE/model_manager/check_integrity.sh" "$EDITION" "$MODELS"; then
    echo '[REUSE] Verified models'
else
    [[ "$MODE" == --install ]] || fail 'Model integrity failed; no files modified'
    # Only automatically populate missing/empty language stores. Avoid silently repairing existing data.
    for lang in "${LANGS[@]}"; do
        if bash "$BASE/model_manager/check_integrity.sh" "$lang" "$MODELS"; then continue; fi
        if [[ -d "$MODELS/$lang" && -n "$(find "$MODELS/$lang" -mindepth 1 -print -quit)" ]]; then
            fail "Existing $lang model store incomplete or corrupt; use a separate empty store or explicitly repair it"
        fi
        if [[ "$lang" == telugu && -z "${HF_TOKEN:-}" ]]; then fail 'Telugu download requires your authorized HF_TOKEN in the environment'; fi
        bash "$BASE/model_manager/download.sh" "$lang" "$MODELS"
    done
    bash "$BASE/model_manager/check_integrity.sh" "$EDITION" "$MODELS"
fi
echo '===== STORAGE ====='
docker system df
du -sh "$MODELS"
df -h "$MODELS"
echo 'COMMON RUNTIME PREPARATION: PASSED'
