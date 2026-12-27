#!/usr/bin/env bash
# QM Voice Studio portable-v2, Linux/WSL runtime development launcher.
set -euo pipefail
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
CORE="$BASE/portable-v2"
PREFIX=qm-portable-v2
STUDIO="$PREFIX-web"
NET="$PREFIX-engine"
FRONT="$PREFIX-front"
IMAGE=qm-studio:portable-v2
URL=http://127.0.0.1:8770
ACTION=${1:-start}
EDITION=${2:-mixed}
MODE=${3:-auto}
fail() { echo "[ERROR] $*" >&2; exit 1; }
owned() { [[ "$(docker container inspect --format '{{index .Config.Labels "org.qm.runtime"}}' "$1" 2>/dev/null)" == "$PREFIX" ]]; }
http() {
    docker exec "$STUDIO" python3 -c 'import sys,urllib.request,urllib.error
path=sys.argv[1]
req=urllib.request.Request("http://127.0.0.1:8770"+path,data=b"{}" if path=="/api/shutdown" else None,headers={"X-QM-Local":"1","Content-Type":"application/json"})
try:
 with urllib.request.urlopen(req,timeout=12) as r: print(r.read().decode())
except urllib.error.HTTPError as e:
 print(e.read().decode(),file=sys.stderr); sys.exit(1)' "$1"
}
command -v docker >/dev/null || fail 'Docker not installed'
docker info >/dev/null 2>&1 || fail 'Docker unavailable'
case "$ACTION" in
 status)
    docker ps -a --filter "label=org.qm.runtime=$PREFIX" --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
    if owned "$STUDIO" && [[ "$(docker inspect -f '{{.State.Running}}' "$STUDIO")" == true ]]; then http /api/health; else echo 'Studio is not running.'; fi
    exit ;;
 stop)
    owned "$STUDIO" || fail 'No owned portable Studio container'
    http /api/shutdown || fail 'Shutdown refused or unavailable. Use Exit Studio when idle.'
    echo 'Shutdown requested; the start launcher will clean up the containers.'
    exit ;;
 start) ;;
 *) fail 'Usage: start [english|telugu|mixed] [auto|cpu|cuda], status, or stop' ;;
esac
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) fail 'Invalid edition';; esac
case "$MODE" in auto|cpu|cuda) ;; *) fail 'Invalid compute mode';; esac
# Linux/WSL host lock. A native macOS installer will need a compatible lock adapter.
command -v flock >/dev/null || fail 'flock is required by this Linux/WSL launcher'
LOCKDIR="$HOME/.local/state/qm-voice-studio"
mkdir -p "$LOCKDIR"
exec 9>"$LOCKDIR/portable-v2.lock"
flock -n 9 || fail 'Another portable Studio launcher is active'
for name in "$STUDIO" "$PREFIX-english" "$PREFIX-telugu"; do
    if docker container inspect "$name" >/dev/null 2>&1; then fail "Existing container $name; inspect previous session before retrying. Nothing removed."; fi
done
for net in "$NET" "$FRONT"; do
    if docker network inspect "$net" >/dev/null 2>&1; then fail "Existing network $net; inspect previous session before retrying."; fi
done
# Avoid simultaneous use of the same engines by Beta 1 or another test session.
for image in qm-chatterbox-turbo:bundle-v1 qm-indicf5:bundle-v1; do
    [[ -z "$(docker ps -q --filter "ancestor=$image")" ]] || fail "Engine already running ($image). Exit the other Studio first."
done
if command -v systemctl >/dev/null; then
    for ed in english telugu mixed; do
        if systemctl --user is-active --quiet "qm-voice-studio-$ed.service" 2>/dev/null; then fail "Exit Linux Beta 1 ($ed) first"; fi
    done
fi
MODELS="${QM_MODELS_ROOT:-$HOME/QM_VOICE_STUDIO/mixed/models}"
WORK="${QM_WORKSPACE:-$HOME/QM_VOICE_STUDIO/portable-v2/workspace}"
mkdir -p "$WORK"
WORK="$(cd "$WORK" && pwd -P)"
MODELS="$(cd "$MODELS" && pwd -P)"
for p in "$CORE" "$WORK" "$MODELS"; do case "$p" in *,*|*$'\n'*) fail 'Mount paths cannot contain commas or newlines';; esac; done
[[ "$WORK" != "$MODELS" && "$WORK/" != "$MODELS/"* && "$MODELS/" != "$WORK/"* ]] || fail 'Model and workspace directories must be separate'
for lang in "${LANGS[@]}"; do mkdir -p "$WORK/voices/$lang"; done
mkdir -p "$WORK/studio/runtime_logs"
LOGS="$WORK/studio/runtime_logs"
for f in "$CORE/source/studio/Dockerfile" "$CORE/source/studio/web_container.py" "$CORE/source/common/engine_api.py" "$BASE/branding/icon-32.png"; do test -f "$f" || fail "Missing $f"; done
FINGERPRINT="$( { printf '%s  Dockerfile\n' "$(sha256sum "$CORE/source/studio/Dockerfile" | cut -d' ' -f1)"; printf '%s  web_container.py\n' "$(sha256sum "$CORE/source/studio/web_container.py" | cut -d' ' -f1)"; printf '%s  favicon.png\n' "$(sha256sum "$BASE/branding/icon-32.png" | cut -d' ' -f1)"; } | sha256sum | cut -d' ' -f1)"
[[ "$(docker image inspect --format '{{index .Config.Labels "org.qm.studio.source"}}' "$IMAGE")" == "$FINGERPRINT" ]] || fail 'Studio image missing or source fingerprint mismatch; run the verified Studio build first'
engine_config() {
    case "$1" in
      english) ENG=qm-chatterbox-turbo:bundle-v1; PY=/opt/chatterbox/bin/python; PORT=8001; HF=/tmp/qm-english-hf; MIN_FREE=3650;;
      telugu) ENG=qm-indicf5:bundle-v1; PY=/opt/indicf5/bin/python; PORT=8002; HF=/studio/models/telugu/huggingface; MIN_FREE=2000;;
    esac
}
for lang in "${LANGS[@]}"; do
    engine_config "$lang"
    docker image inspect "$ENG" >/dev/null
    grep -q '# QM portable compute mode v1' "$CORE/source/$lang/studio.py" || fail "Unpatched $lang engine"
done
bash "$BASE/model_manager/check_integrity.sh" "$EDITION" "$MODELS"
# Test actual CUDA computation inside each selected engine. No host nvidia-smi requirement.
probe() {
    local lang
    for lang in "${LANGS[@]}"; do
        engine_config "$lang"
        echo "CUDA probe: $lang ($*)"
        if ! docker run --rm --pull never --network none "$@" "$ENG" "$PY" -c 'import sys,torch
assert torch.cuda.is_available(), "CUDA unavailable"
free,total=torch.cuda.mem_get_info(0)
print(torch.cuda.get_device_name(0), "free MiB", free//1048576, "total MiB", total//1048576)
assert free//1048576 >= int(sys.argv[1]), "Insufficient free GPU memory for this baseline"
a=torch.ones((32,32),device="cuda"); b=a@a; torch.cuda.synchronize(); assert b.sum().item()==32768
print("CUDA COMPUTATION: PASSED")' "$MIN_FREE"; then return 1; fi
    done
}
GPU=()
ACTIVE=cpu
if [[ "$MODE" != cpu ]]; then
    if probe --runtime=runc --device nvidia.com/gpu=all; then GPU=(--runtime=runc --device nvidia.com/gpu=all); ACTIVE=cuda
    elif probe --gpus all; then GPU=(--gpus all); ACTIVE=cuda
    elif [[ "$MODE" == cuda ]]; then fail 'Explicit CUDA requested, but no tested GPU configuration passed'
    else echo '[FALLBACK] GPU probe failed; using CPU'; fi
fi
if [[ "$ACTIVE" == cpu ]]; then GPU=(--runtime=runc -e CUDA_VISIBLE_DEVICES=); fi
printf 'Edition: %s\nRequested: %s\nActive: %s\nWorkspace: %s\nModels: %s\n' "$EDITION" "$MODE" "$ACTIVE" "$WORK" "$MODELS"
CREATED=(); NETWORKS=()
cleanup() {
    local rc=$? name net
    trap - EXIT INT TERM
    for name in "${CREATED[@]}"; do
        docker logs --tail 300 "$name" >"$LOGS/${name##*-}.log" 2>&1 || true
        docker rm -f "$name" >/dev/null || { echo "[WARN] Could not remove $name"; rc=1; }
    done
    for net in "${NETWORKS[@]}"; do docker network rm "$net" >/dev/null || { echo "[WARN] Could not remove $net"; rc=1; }; done
    echo '===== POST-SESSION STORAGE ====='
    docker system df || true
    du -sh "$WORK" "$MODELS" || true
    df -h / || true
    echo 'Workspace preserved. Session cleanup finished.'
    exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
docker network create --internal --label "org.qm.runtime=$PREFIX" "$NET" >/dev/null; NETWORKS+=("$NET")
docker network create --label "org.qm.runtime=$PREFIX" "$FRONT" >/dev/null; NETWORKS+=("$FRONT")
for lang in "${LANGS[@]}"; do
    engine_config "$lang"; NAME="$PREFIX-$lang"
    docker create --pull never --name "$NAME" --label "org.qm.runtime=$PREFIX" --network "$NET" --network-alias "qm-$lang" \
       "${GPU[@]}" --log-driver json-file --log-opt max-size=10m --log-opt max-file=1 \
       -e HF_HOME="$HF" -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e HF_MODULES_CACHE=/tmp/hf_modules \
       -e TORCH_HOME="/studio/models/$lang/torch" -e OMP_NUM_THREADS=6 -e MKL_NUM_THREADS=6 \
       --mount "type=bind,source=$CORE/source/$lang,target=/studio/$lang,readonly" \
       --mount "type=bind,source=$CORE/source/common,target=/opt/qm-api,readonly" \
       --mount "type=bind,source=$MODELS,target=/studio/models,readonly" \
       --mount "type=bind,source=$WORK/voices,target=/studio/voices,readonly" \
       -w /studio "$ENG" "$PY" -u /opt/qm-api/engine_api.py --language "$lang" --device "$ACTIVE" --port "$PORT" >/dev/null
    CREATED+=("$NAME"); docker start "$NAME" >/dev/null
done
docker create --pull never --name "$STUDIO" --label "org.qm.runtime=$PREFIX" --network "$FRONT" --publish 127.0.0.1:8770:8770 \
    --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
    --log-driver json-file --log-opt max-size=10m --log-opt max-file=1 \
    --mount "type=bind,source=$WORK,target=/workspace" \
    "$IMAGE" --workspace /workspace --edition "$EDITION" --device "$ACTIVE" --port 8770 >/dev/null
CREATED+=("$STUDIO"); docker network connect "$NET" "$STUDIO"; docker start "$STUDIO" >/dev/null
READY=0
for ((i=0;i<60;i++)); do
    if http /api/health >"$LOGS/health.json" 2>"$LOGS/health-error.log"; then READY=1; break; fi
    [[ "$(docker inspect -f '{{.State.Running}}' "$STUDIO")" == true ]] || fail 'Studio exited during startup'
    sleep 1
done
[[ "$READY" == 1 ]] || fail 'Studio health check failed'
cat "$LOGS/health.json"
echo "STUDIO READY: $URL"
echo 'Leave this launcher running. Use Exit Studio when idle, or stop from another terminal.'
# Signals request the same busy-protected shutdown used by the browser.
request_stop() { if ! http /api/shutdown; then echo 'Shutdown refused; launcher will remain active. Finish the job and use Exit Studio.' >&2; fi; }
trap request_stop INT TERM
while [[ "$(docker inspect -f '{{.State.Running}}' "$STUDIO")" == true ]]; do sleep 2 || true; done
CODE="$(docker inspect -f '{{.State.ExitCode}}' "$STUDIO")"
[[ "$CODE" == 0 ]] || fail "Studio exited with code $CODE"
echo 'STUDIO EXITED NORMALLY'
