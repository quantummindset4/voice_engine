#!/usr/bin/env bash
set -euo pipefail

KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
BASE=$(cd "${1:-$PWD}" && pwd -P)

OLD=qm-voice-studio-portable-v2-dev1.tar.gz
A=qm-voice-studio-portable-v2-dev3.tar.gz
EXE=QM_Voice_Studio_V2_Windows_Dev3_Setup.exe

COMMON="$BASE/dist/common"
DIST="$BASE/dist/windows"

mkdir -p "$COMMON" "$DIST"

command -v makensis >/dev/null
command -v python3 >/dev/null

S=$(mktemp -d)
trap 'rm -rf -- "$S"' EXIT

echo '===== VERIFY DEV1 BASELINE ====='

(cd "$COMMON"; sha256sum -c "$OLD.sha256")

mkdir "$S/payload" "$S/package"

tar -xzf "$COMMON/$OLD" -C "$S/payload"

APP="$S/payload/qm-voice-studio"

(cd "$APP"; sha256sum -c SHA256SUMS)

echo '===== INTEGRATE DEV3 SOURCE ====='

install -m 644 "$KIT/common/Dockerfile" \
    "$APP/portable-v2/source/studio/Dockerfile"

install -m 755 "$KIT/common/prepare_runtime.sh" \
    "$APP/installers/common/prepare_runtime.sh"

python3 - "$APP" <<'PY'
from pathlib import Path
import sys

app = Path(sys.argv[1])
p = app / "portable-v2/runtime/launcher.sh"
s = p.read_text()

assert "qm-studio:portable-v2" in s

p.write_text(s.replace(
    "qm-studio:portable-v2",
    "qm-studio:portable-v2-dev3"
))

for p in app.rglob("*.py"):
    compile(p.read_bytes(), str(p), "exec")

print("[PASS] Python source validation")
PY

echo '===== GENERATE DEV3 CHECKSUMS ====='

(
    cd "$APP"
    find . -type f ! -name SHA256SUMS -print0 |
        LC_ALL=C sort -z |
        xargs -0 sha256sum > SHA256SUMS

    sha256sum -c SHA256SUMS
)

echo '===== BUILD DEV3 COMMON PAYLOAD ====='

P="$S/package"

tar -czf "$P/$A" \
    -C "$S/payload" qm-voice-studio

(cd "$P"; sha256sum "$A" > "$A.sha256")

mkdir "$S/verify"
tar -xzf "$P/$A" -C "$S/verify"

(cd "$S/verify/qm-voice-studio"; sha256sum -c SHA256SUMS)

echo '===== PREPARE WINDOWS PACKAGE ====='

cp "$APP/branding/icon.ico" "$P/icon.ico"

for f in \
    setup.nsi \
    bootstrap.sh \
    create-user.sh \
    check-telugu.sh \
    start-docker.sh \
    setup.ps1 \
    launch.ps1 \
    launch.vbs \
    install-runtime.sh \
    windows-run.sh \
    README.md
do
    cp "$KIT/$f" "$P/"
done

for f in "$P"/*.sh; do
    bash -n "$f"
    echo "[PASS] $(basename "$f")"
done

bash -n "$APP/installers/common/prepare_runtime.sh"
bash -n "$APP/portable-v2/runtime/launcher.sh"

if grep -n 'bash -c' "$P/setup.ps1" "$P/launch.ps1"; then
    echo 'ERROR: Nested Bash command remains'
    exit 1
fi

echo '===== BUILD WINDOWS DEV3 EXECUTABLE ====='

(cd "$P"; makensis -V3 setup.nsi)

test -s "$P/$EXE"

(cd "$P"; sha256sum "$EXE" > "$EXE.sha256")

cp "$P/$A" "$P/$A.sha256" "$COMMON/"
cp "$P/$EXE" "$P/$EXE.sha256" "$DIST/"

(cd "$COMMON"; sha256sum -c "$A.sha256")
(cd "$DIST"; sha256sum -c "$EXE.sha256")

echo '===== DEV3 BUILD RESULTS ====='

ls -lh "$COMMON/$A"*
ls -lh "$DIST/$EXE"*

echo 'WINDOWS DEV3 PACKAGE BUILD: PASSED'
echo 'Native Windows acceptance remains pending.'

docker system df
df -h /
