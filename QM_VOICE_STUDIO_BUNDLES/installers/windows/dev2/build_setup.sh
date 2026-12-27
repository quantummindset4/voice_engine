#!/usr/bin/env bash
set -euo pipefail
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
BASE=$(cd "${1:-$PWD}" && pwd -P)
A=qm-voice-studio-portable-v2-dev1.tar.gz
D=qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb
COMMON="$BASE/dist/common"; LINUX="$BASE/dist/linux"; DIST="$BASE/dist/windows"
(cd "$COMMON"; sha256sum -c "$A.sha256")
(cd "$LINUX"; sha256sum -c "$D.sha256")
# Freeze the tested Linux beta and the exact common payload without overwriting older archives.
REL="$BASE/releases/linux/0.2.0-beta2"; mkdir -p "$REL" "$DIST"
for f in "$COMMON/$A" "$COMMON/$A.sha256" "$LINUX/$D" "$LINUX/$D.sha256"; do
    dest="$REL/${f##*/}"
    if [[ -e "$dest" ]]; then cmp "$f" "$dest"; else cp -- "$f" "$dest"; fi
done
(cd "$REL"; sha256sum -c "$A.sha256"; sha256sum -c "$D.sha256")
command -v makensis >/dev/null || { echo 'Install NSIS: sudo apt install --no-install-recommends nsis'; exit 1; }
S=$(mktemp -d); trap 'rm -rf -- "$S"' EXIT
mkdir "$S/check"; tar -xzf "$COMMON/$A" -C "$S/check"
(cd "$S/check/qm-voice-studio"; sha256sum -c SHA256SUMS)
cp "$S/check/qm-voice-studio/branding/icon.ico" "$S/icon.ico"
cp "$COMMON/$A" "$COMMON/$A.sha256" "$S/"
for f in setup.nsi bootstrap.sh setup.ps1 launch.ps1 launch.vbs install-runtime.sh windows-run.sh README.md; do cp "$KIT/$f" "$S/"; done
bash -n "$S/bootstrap.sh"; bash -n "$S/install-runtime.sh"; bash -n "$S/windows-run.sh"
(cd "$S"; makensis -V3 setup.nsi)
EXE=QM_Voice_Studio_V2_Windows_Dev2_Setup.exe
mv "$S/$EXE" "$DIST/$EXE"
(cd "$DIST"; sha256sum "$EXE" > "$EXE.sha256"; sha256sum -c "$EXE.sha256")
ls -lh "$DIST/$EXE"*
echo 'WINDOWS DEVELOPMENT SETUP: BUILT (Windows acceptance pending)'
docker system df; df -h /
