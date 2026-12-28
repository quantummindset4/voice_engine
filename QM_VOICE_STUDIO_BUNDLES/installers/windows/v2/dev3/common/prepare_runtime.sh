#!/usr/bin/env bash
# Common runtime preparation for Linux/WSL on AMD64.
set -euo pipefail
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
CORE="$BASE/portable-v2"
EDITION="${1:-mixed}"
MODELS="${2:?Supply the model directory}"
MODE="${3:---reuse-only}"
fail(){ echo "[ERROR] $*" >&2; exit 1; }
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) fail 'Invalid edition';; esac
case "$MODE" in --reuse-only|--install) ;; *) fail 'Use --reuse-only or --install';; esac
[[ "$(uname -m)" == x86_64 ]] || fail 'Current CUDA-enabled engine build is AMD64 only'
for cmd in docker sha256sum realpath flock; do command -v "$cmd" >/dev/null || fail "Missing $cmd"; done
docker info >/dev/null || fail 'Docker unavailable'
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
        docker buildx build --platform linux/amd64 --load --progress=plain \
            --build-arg "UV_VERSION=$UV" --build-arg "PYTHON_VERSION=$PYVER" \
            --build-arg "VENV_PATH=$VENV" -f "$BASE/engines/Dockerfile" \
            -t "$IMG" "$BASE/engines/$lang"
    fi
    [[ "$(docker image inspect -f '{{.Architecture}}' "$IMG")" == amd64 ]] || fail "Unexpected architecture: $IMG"
    docker run --rm --pull never --network none --runtime=runc \
        -e CUDA_VISIBLE_DEVICES= "$IMG" "$VENV/bin/python" -c \
        'import torch,torchaudio; assert torch.__version__=="2.6.0+cu124"; assert torchaudio.__version__=="2.6.0+cu124"; assert torch.ones(4).sum().item()==4; print("ENGINE CPU SMOKE: PASSED")'
done
echo '===== PREPARE STUDIO IMAGE ====='
STUDIO=qm-studio:portable-v2-dev3
CONTEXT="$CORE/source/studio"
FP="$(cd "$CONTEXT"; sha256sum Dockerfile web_container.py favicon.png | sha256sum | cut -d' ' -f1)"

validate_studio() {
    local image="$1"

    [[ "$(docker image inspect -f '{{.Architecture}}' "$image")" == amd64 ]] || return 1

    docker run --rm --pull never --network none \
        --user 65534:65534 \
        --cap-drop ALL \
        --security-opt no-new-privileges \
        --entrypoint python3 "$image" -c '
import os
import subprocess
from pathlib import Path

assert os.getuid() != 0

base = Path("/opt/qm-studio")
source = base / "web_container.py"
favicon = base / "favicon.png"

compile(source.read_bytes(), str(source), "exec")
assert favicon.read_bytes()
assert source.stat().st_mode & 0o777 == 0o644
assert favicon.stat().st_mode & 0o777 == 0o644

subprocess.run(
    ["ffmpeg", "-version"],
    stdout=subprocess.DEVNULL,
    check=True
)

print("STUDIO NON-ROOT VALIDATION: PASSED")
'
}

if docker image inspect "$STUDIO" >/dev/null 2>&1 &&
   [[ "$(docker image inspect -f '{{index .Config.Labels "org.qm.studio.source"}}' "$STUDIO")" == "$FP" ]] &&
   validate_studio "$STUDIO"; then

    echo "[REUSE] Verified $STUDIO"

else
    [[ "$MODE" == --install ]] || fail 'Studio image requires preparation'

    [[ -z "$(docker ps -q --filter "ancestor=$STUDIO")" ]] ||
        fail 'Exit the running Studio before upgrading'

    CANDIDATE="qm-studio:dev3-candidate-$$"

    cleanup_candidate() {
        docker image rm "$CANDIDATE" >/dev/null 2>&1 || true
    }

    trap cleanup_candidate EXIT

    docker build --platform linux/amd64 --pull=false \
        --label "org.qm.studio.source=$FP" \
        -t "$CANDIDATE" "$CONTEXT"

    validate_studio "$CANDIDATE" ||
        fail 'Candidate validation failed; existing Studio image preserved'

    docker tag "$CANDIDATE" "$STUDIO"

    cleanup_candidate
    trap - EXIT

    echo '[OK] Validated Studio image installed'
fi

echo 'STUDIO IMAGE PREPARATION: PASSED'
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
