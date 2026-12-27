#!/usr/bin/env bash
# Run from the bundle project root; packaging never builds or downloads images/models.
set -euo pipefail
KIT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
BASE="$(cd "${1:-$PWD}" && pwd -P)"
DIST="$BASE/dist/common"
mkdir -p "$DIST"
STAGE="$(mktemp -d)"
trap 'rm -rf -- "$STAGE"' EXIT
PAYLOAD="$STAGE/qm-voice-studio"
FILES=(
 portable-v2/source/english/generate.py
 portable-v2/source/english/studio.py
 portable-v2/source/telugu/generate.py
 portable-v2/source/telugu/studio.py
 portable-v2/source/common/engine_api.py
 portable-v2/source/studio/web_container.py
 portable-v2/source/studio/Dockerfile
 portable-v2/runtime/launcher.sh
 engines/Dockerfile
 engines/english/requirements.lock.txt
 engines/telugu/requirements.lock.txt
 model_manager/download.sh
 model_manager/download_models.py
 model_manager/check_integrity.sh
 model_manager/models.sha256
 installers/common/validate_hf.py
 installers/common/install_progress.py
 branding/icon-32.png
 branding/icon-256.png
 branding/icon.ico
 branding/logo.png
)
for f in "${FILES[@]}"; do
    test -f "$BASE/$f"
    install -D -m "$(stat -c '%a' "$BASE/$f")" "$BASE/$f" "$PAYLOAD/$f"
    echo "[OK] $f"
done
install -m 644 "$BASE/branding/icon-32.png" "$PAYLOAD/portable-v2/source/studio/favicon.png"
install -D -m 755 "$KIT/prepare_runtime.sh" "$PAYLOAD/installers/common/prepare_runtime.sh"
echo '===== IMAGE INVENTORY ====='
for image in qm-chatterbox-turbo:bundle-v1 qm-indicf5:bundle-v1 qm-studio:portable-v2 ubuntu:24.04; do
    identity="$(docker image inspect --format '{{.Id}} {{.Architecture}}' "$image")"
    printf '%s %s\n' "$image" "$identity"
done | tee "$PAYLOAD/image-inventory.txt"
echo '===== STUDIO FINGERPRINT ====='
FP="$(cd "$PAYLOAD/portable-v2/source/studio"; sha256sum Dockerfile web_container.py favicon.png | sha256sum | cut -d' ' -f1)"
test "$(docker image inspect -f '{{index .Config.Labels "org.qm.studio.source"}}' qm-studio:portable-v2)" = "$FP"
echo 'STUDIO FINGERPRINT: PASSED'
find "$PAYLOAD" -name '*.sh' -type f -exec bash -n {} \;
python3 - "$PAYLOAD" <<'PY'
import ast,sys
from pathlib import Path
for p in Path(sys.argv[1]).rglob("*.py"):
    ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
print("PYTHON SOURCE SYNTAX: PASSED")
PY
(
 cd "$PAYLOAD"
 find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
 sha256sum -c SHA256SUMS
)
ARCHIVE=qm-voice-studio-portable-v2-dev1.tar.gz
tar -czf "$STAGE/$ARCHIVE" -C "$STAGE" qm-voice-studio
mkdir "$STAGE/verify"
tar -xzf "$STAGE/$ARCHIVE" -C "$STAGE/verify"
(cd "$STAGE/verify/qm-voice-studio"; sha256sum -c SHA256SUMS)
# Reuse-only acceptance from extracted payload, not development tree.
bash "$STAGE/verify/qm-voice-studio/installers/common/prepare_runtime.sh" mixed \
    "${QM_MODELS_ROOT:-$HOME/QM_VOICE_STUDIO/mixed/models}" --reuse-only
mv "$STAGE/$ARCHIVE" "$DIST/$ARCHIVE"
(cd "$DIST"; sha256sum "$ARCHIVE" > "$ARCHIVE.sha256"; sha256sum -c "$ARCHIVE.sha256")
ls -lh "$DIST/$ARCHIVE"*
echo 'COMMON APPLICATION PAYLOAD: READY'
